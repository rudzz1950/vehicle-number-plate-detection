import cv2
import numpy as np
import onnxruntime as ort
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class ALPR:
    def __init__(self, model_path: str = "best_ALPR_SET3_nosimp.onnx", use_gpu: bool = False):
        """Initialize ALPR with ONNX model.
        
        Args:
            model_path: Path to ONNX model file
            use_gpu: Whether to use GPU for inference
        """
        self.model_path = model_path
        self.use_gpu = use_gpu
        self.session = self._initialize_session()
        self.class_names = ['license_plate', 'car', 'truck', 'bus', 'bike', 'auto']
        self.colors = {
            'license_plate': (0, 0, 255),    # Red
            'vehicle': (0, 255, 0),          # Green for all vehicles
        }
        
    def _initialize_session(self) -> ort.InferenceSession:
        """Initialize ONNX runtime session."""
        providers = ['CUDAExecutionProvider'] if self.use_gpu else ['CPUExecutionProvider']
        try:
            session = ort.InferenceSession(self.model_path, providers=providers)
            logger.info(f"Successfully loaded ONNX model from {self.model_path}")
            return session
        except Exception as e:
            logger.error(f"Error initializing ONNX runtime session: {e}")
            raise
    
    def letterbox(self, im: np.ndarray, new_shape: Tuple[int, int] = (640, 640), 
                 color: Tuple[int, int, int] = (114, 114, 114), 
                 auto: bool = False, scaleup: bool = True, stride: int = 32) -> Tuple[np.ndarray, float, Tuple[float, float]]:
        """Resize and pad image while meeting stride-multiple constraints."""
        shape = im.shape[:2]  # current shape [height, width]
        if isinstance(new_shape, int):
            new_shape = (new_shape, new_shape)

        # Scale ratio (new / old)
        r = min(new_shape[0] / shape[0], new_shape[1] / shape[1])
        if not scaleup:  # only scale down, do not scale up (for better val mAP)
            r = min(r, 1.0)

        # Compute padding
        new_unpad = int(round(shape[1] * r)), int(round(shape[0] * r))
        dw, dh = new_shape[1] - new_unpad[0], new_shape[0] - new_unpad[1]

        if auto:  # minimum rectangle
            dw, dh = np.mod(dw, stride), np.mod(dh, stride)

        dw /= 2  # divide padding into 2 sides
        dh /= 2

        if shape[::-1] != new_unpad:  # resize
            im = cv2.resize(im, new_unpad, interpolation=cv2.INTER_LINEAR)
            
        top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
        left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
        im = cv2.copyMakeBorder(im, top, bottom, left, right, cv2.BORDER_CONSTANT, value=color)
        return im, r, (dw, dh)
    
    def preprocess(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image for model inference."""
        img, ratio, dwdh = self.letterbox(image, auto=False)
        img = img.transpose((2, 0, 1))  # HWC to CHW
        img = np.expand_dims(img, 0)    # Add batch dimension
        img = np.ascontiguousarray(img)
        img = img.astype(np.float32) / 255.0
        return img, ratio, dwdh
    
    def postprocess(self, outputs: np.ndarray, ratio: float, dwdh: Tuple[float, float], 
                   conf_thres: float = 0.25, iou_thres: float = 0.45) -> List[Dict[str, Any]]:
        """Process model outputs into detections."""
        detections = []
        
        # Process each detection
        for detection in outputs:
            x1, y1, x2, y2, conf, cls = detection
            if conf > conf_thres:
                # Convert coordinates back to original image space
                x1 = int((x1 - dwdh[0]) / ratio)
                y1 = int((y1 - dwdh[1]) / ratio)
                x2 = int((x2 - dwdh[0]) / ratio)
                y2 = int((y2 - dwdh[1]) / ratio)
                
                cls_id = int(cls)
                label = self.class_names[cls_id] if cls_id < len(self.class_names) else str(cls_id)
                
                detections.append({
                    'bbox': [x1, y1, x2, y2],
                    'confidence': float(conf),
                    'class': label,
                    'class_id': cls_id,
                    'timestamp': datetime.utcnow().isoformat()
                })
                
        return detections
    
    def detect(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """Run detection on a single image."""
        # Preprocess
        img, ratio, dwdh = self.preprocess(image)
        
        # Get input and output names
        input_name = self.session.get_inputs()[0].name
        output_name = self.session.get_outputs()[0].name
        
        # Run inference
        outputs = self.session.run([output_name], {input_name: img})[0]
        
        # Postprocess
        detections = self.postprocess(outputs, ratio, dwdh)
        return detections
    
    def draw_detections(self, image: np.ndarray, detections: List[Dict[str, Any]]) -> np.ndarray:
        """Draw detections on the image."""
        img = image.copy()
        
        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            label = det['class']
            conf = det['confidence']
            
            # Choose color based on class
            color = self.colors['vehicle'] if label != 'license_plate' else self.colors['license_plate']
            
            # Draw rectangle
            cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
            
            # Create label with confidence
            label_text = f"{label} {conf:.2f}"
            
            # Get text size
            (text_width, text_height), _ = cv2.getTextSize(
                label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2
            )
            
            # Draw background rectangle for text
            cv2.rectangle(
                img,
                (x1, y1 - 25),
                (x1 + text_width, y1),
                color,
                -1
            )
            
            # Draw text
            cv2.putText(
                img,
                label_text,
                (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2,
                cv2.LINE_AA
            )
            
        return img
