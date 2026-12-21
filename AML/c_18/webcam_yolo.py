"""
Real-time YOLO Object Detection from Webcam
-------------------------------------------
Requirements:
    pip install ultralytics opencv-python
Usage:
    python webcam_yolo.py
Press 'q' to quit.
"""

import cv2
from ultralytics import YOLO

# -------------------------------------------------
# 1. Load YOLO model (you can replace with your own)
# -------------------------------------------------
# Example: model = YOLO("runs/detect/train/weights/best.pt")
model = YOLO("yolo11n.pt")  # lightweight pretrained model

# -------------------------------------------------
# 2. Initialize webcam
# -------------------------------------------------
cap = cv2.VideoCapture(0)  # 0 = default webcam
if not cap.isOpened():
    print("Cannot open webcam")
    exit()

# -------------------------------------------------
# 3. Process frames in real time
# -------------------------------------------------
while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame")
        break

    # Run YOLO detection
    results = model.predict(frame, conf=0.4, verbose=False)

    # Draw bounding boxes and labels on the frame
    annotated_frame = results[0].plot()

    # Display
    cv2.imshow("Webcam Detection", annotated_frame)

    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# -------------------------------------------------
# 4. Release resources
# -------------------------------------------------
cap.release()
cv2.destroyAllWindows()