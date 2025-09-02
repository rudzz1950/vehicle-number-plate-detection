import cv2
import time
import requests
import random
import numpy as np
import onnxruntime as ort
from PIL import Image
from pathlib import Path
from collections import OrderedDict, namedtuple

# Set up ONNX session
cuda = False  # Use CPU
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
video_path = 'ALPR_2.mp4'  # Update with your video path
cap = cv2.VideoCapture(video_path)

# Get video properties
fps = cap.get(cv2.CAP_PROP_FPS)
frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Output video path
output_video_path = 'output.avi'  # Update with your desired output video path
fourcc = cv2.VideoWriter_fourcc(*'XVID')
out = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))

# Track time for calculating FPS
start_time = time.time()
frames_processed = 0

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
        box = np.array([x0, y0, x1, y1])
        box -= np.array(dwdh * 2)
        box /= ratio
        box = box.round().astype(np.int32).tolist()
        cls_id = int(cls_id)
        score = round(float(score), 3)

       
        # Print detected classes
        if cls_id == 0:  # License plate
            print(f"Frame {frame_idx + 1}, Object {i + 1}: Class: {names[cls_id]}, Confidence: {score:.3f}")
        else:  # Vehicle (car, truck, bus, bike, auto)
            print(f"Frame {frame_idx + 1}, Object {i + 1}: Class: vehicle, Confidence: {score:.3f}")

        # Draw bounding boxes
        color = class_colors['license_plate'] if cls_id == 0 else class_colors['vehicle']
        cv2.rectangle(image, (box[0], box[1]), (box[2], box[3]), color, 2)
        cv2.putText(image, f'{"license_plate" if cls_id == 0 else "vehicle"} {score:.2f}', (box[0], box[1] - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

    # Write the frame to the output video
    out.write(image)

    frames_processed += 1
    if frames_processed % 20 == 0:
        elapsed_time = time.time() - start_time
        batch_fps = 20 / elapsed_time
        print(f"FPS for last 20 frames: {batch_fps:.2f}")
        start_time = time.time()

# Release video capture and writer
cap.release()
out.release()

# Calculate and print overall average FPS
elapsed_time = time.time() - start_time
average_fps = frame_count / elapsed_time
print(f"Average FPS: {average_fps}")
