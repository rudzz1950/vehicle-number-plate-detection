import cv2
import time
import requests
import random
import numpy as np
import onnxruntime as ort
from PIL import Image
from pathlib import Path
from collections import OrderedDict, namedtuple
from paddleocr import PaddleOCR, draw_ocr
import os

# Set up ONNX session
cuda = True  # Use CPU
w = "best_ALPR_SET3_nosimp.onnx"
providers = 'CUDAExecutionProvider' if cuda else 'CPUExecutionProvider'

# Use the specified provider for ONNX runtime
try:
    session = ort.InferenceSession(w, providers=['CPUExecutionProvider'])
except Exception as e:
    print(f"Error initializing ONNX runtime session: {e}")
    # Handle the error or provide an alternative execution path

def letterbox(im, new_shape=(640, 640), color=(114, 114, 114), auto=True, scaleup=True, stride=32):
    # Resize and pad image while meeting stride-multiple constraints
    shape = im.shape[:2]  # current shape [height, width]
    if isinstance(new_shape, int):
        new_shape = (new_shape, new_shape)

    # Scale ratio (new / old)
    r = min(new_shape[0] / shape[0], new_shape[1] / shape[1])
    if not scaleup:  # only scale down, do not scale up (for better val mAP)
        r = min(r, 1.0)

    # Compute padding
    new_unpad = int(round(shape[1] * r)), int(round(shape[0] * r))
    dw, dh = new_shape[1] - new_unpad[0], new_shape[0] - new_unpad[1]  # wh padding

    if auto:  # minimum rectangle
        dw, dh = np.mod(dw, stride), np.mod(dh, stride)  # wh padding

    dw /= 2  # divide padding into 2 sides
    dh /= 2

    if shape[::-1] != new_unpad:  # resize
        im = cv2.resize(im, new_unpad, interpolation=cv2.INTER_LINEAR)
    top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
    left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
    im = cv2.copyMakeBorder(im, top, bottom, left, right, cv2.BORDER_CONSTANT, value=color)  # add border
    return im, r, (dw, dh)

# Define class names and colors
names = ['license_plate', 'car', 'truck', 'bus', 'bike', 'auto']
class_colors = {
    'license_plate': [255, 0, 0],  # Red
    'vehicle': [0, 255, 0],  # Green (common color for all vehicles)
}

# Open video capture
video_path = r"C:\Users\L4ZER\Music\JIO\alpr\video.mp4"  # Update with your video path
cap = cv2.VideoCapture(video_path)

# Get video properties
fps = cap.get(cv2.CAP_PROP_FPS)
frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Output video path
output_video_path = 'pout4.avi'  # Update with your desired output video path
fourcc = cv2.VideoWriter_fourcc(*'XVID')
out = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))

# Output file path for license plate numbers
output_file_path = 'seconds_license_plate_numbers1.txt'

# Create output directories if they don't exist
output_dir_ve_with_l = 've_with_l'
output_dir_ve_without_l = 've_without_l'
os.makedirs(output_dir_ve_with_l, exist_ok=True)
os.makedirs(output_dir_ve_without_l, exist_ok=True)

# Open the file in append mode
with open(output_file_path, 'a') as output_file:
    # Track time for calculating FPS
    start_time = time.time()
    frames_processed = 0

    # Initialize PaddleOCR
    ocr = PaddleOCR(use_angle_cls=True, lang='en')  # You can adjust parameters based on your needs

    # Process each frame in the video
    for frame_idx in range(frame_count):
        ret, img = cap.read()
        if not ret:
            break

        ori_images = [img.copy()]
        image = img.copy()
        image, ratio, dwdh = letterbox(image, auto=False)
        image = image.transpose((2, 0, 1))
        image = np.expand_dims(image, 0)
        image = np.ascontiguousarray(image)

        im = image.astype(np.float32)
        im /= 255

        outname = [i.name for i in session.get_outputs()]
        inname = [i.name for i in session.get_inputs()]

        inp = {inname[0]: im}

        # ONNX inference
        outputs = session.run(outname, inp)[0]

        for i, (batch_id, x0, y0, x1, y1, cls_id, score) in enumerate(outputs):
            image = ori_images[int(batch_id)]
            license_plate_bbox = np.array([x0, y0, x1, y1])  # Bounding box coordinates for the license plate
            license_plate_bbox -= np.array(dwdh * 2)
            license_plate_bbox /= ratio
            license_plate_bbox = license_plate_bbox.round().astype(np.int32).tolist()
            cls_id = int(cls_id)
            score = round(float(score), 3)

            # Print detected classes
            if cls_id == 0:  # License plate
                print(f"Frame {frame_idx + 1}, Object {i + 1}: Class: {names[cls_id]}, Confidence: {score:.3f}")

                # Extract license plate region
                plate_roi = image[license_plate_bbox[1]:license_plate_bbox[3], license_plate_bbox[0]:license_plate_bbox[2]]

                # Use PaddleOCR for license plate recognition
                result = ocr.ocr(plate_roi, cls=True)

                # Process PaddleOCR result
                if result and result[0]:
                    line = result[0]
                    for word_info in line:
                        word = word_info[-1]
                        print(f"License Plate Number: {word}, Detected at Time: {frame_idx / fps} seconds")
                        
                        # Write license plate number and time to the output file
                        output_file.write(f"License Plate Number: {word}, Detected at Time: {frame_idx / fps} seconds\n")

                        # Draw license plate OCR text above the bounding box
                        cv2.putText(image, f"Plate: {word}", (license_plate_bbox[0], license_plate_bbox[1] - 20),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

                # Save image with license plate
                cv2.imwrite(f"{output_dir_ve_with_l}/vehicle_{frame_idx}_{i}.jpg", image)

            else:  # Vehicle (car, truck, bus, bike, auto)
                print(f"Frame {frame_idx + 1}, Object {i + 1}: Class: vehicle, Confidence: {score:.3f}")
                vehicle_img = image[license_plate_bbox[1]:license_plate_bbox[3], license_plate_bbox[0]:license_plate_bbox[2]]
                if np.any(vehicle_img):
                    # Save vehicle image without license plate
                    cv2.imwrite(f"{output_dir_ve_without_l}/vehicle_{frame_idx}_{i}.jpg", vehicle_img)
                else:
                    print("Empty vehicle image encountered.")

            # Draw bounding boxes
            color = class_colors['license_plate'] if cls_id == 0 else class_colors['vehicle']
            cv2.rectangle(image, (license_plate_bbox[0], license_plate_bbox[1]), (license_plate_bbox[2], license_plate_bbox[3]), color, 2)
            cv2.putText(image, f'{"license_plate" if cls_id == 0 else "vehicle"} {score:.2f}', (license_plate_bbox[0], license_plate_bbox[1] - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

        # Write the frame to the output video
        out.write(image)

        frames_processed += 1
        if frames_processed % int(fps):  # Process every second
            elapsed_time = time.time() - start_time
            batch_fps = frames_processed / elapsed_time
            print(f"FPS for last {frames_processed} frames: {batch_fps:.2f}")
            start_time = time.time()

# Release video capture and writer
cap.release()
out.release()

# Close the output file
output_file.close()
