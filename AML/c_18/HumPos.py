import cv2
from ultralytics import YOLO

model = YOLO("yolo11n-pose.pt")

cap = cv2.VideoCapture(0)

while cap.isOpened():

    success, frame = cap.read()

    if not success:
        break

    results = model.predict(frame, verbose=False)

    annotated_frame = results[0].plot()

    cv2.imshow("Human Pose Estimation", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()