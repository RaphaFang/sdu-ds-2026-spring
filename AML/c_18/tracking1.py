
import cv2
from ultralytics import YOLO

model = YOLO("yolo11n.pt")

cap = cv2.VideoCapture("AML/c_18/13629415_3840_2160_60fps.mp4") # 18437773-uhd_3840_2160_50fps

# Counting line (vertical)
line_x = 400

# Store previous positions and counted IDs
previous_positions = {}
counted_ids = set()

left_to_right = 0
right_to_left = 0

while cap.isOpened():

    success, frame = cap.read()

    if not success:
        break

    frame = cv2.resize(frame, (960, 540))

    results = model.track(
        frame,
        persist=True,
        tracker="bytetrack.yaml",
        classes=[1, 2, 3, 5, 7],
        conf=0.4,
        verbose=False
    )

    annotated_frame = results[0].plot()

    if results[0].boxes.id is not None:

        boxes = results[0].boxes.xyxy.cpu().numpy()
        track_ids = results[0].boxes.id.int().cpu().tolist()

        for box, track_id in zip(boxes, track_ids):

            x1, y1, x2, y2 = box

            # Calculate bounding box center
            cx = int((x1 + x2) / 2)
            cy = int((y1 + y2) / 2)

            # Draw center point
            cv2.circle(
                annotated_frame,
                (cx, cy), 4, (0, 255, 255), -1
            )

            if track_id in previous_positions:

                previous_x = previous_positions[track_id]

                if track_id not in counted_ids:

                    # Left to right
                    if previous_x < line_x <= cx:

                        left_to_right += 1
                        counted_ids.add(track_id)

                    # Right to left
                    elif previous_x > line_x >= cx:

                        right_to_left += 1
                        counted_ids.add(track_id)

            # Update previous position
            previous_positions[track_id] = cx

    # Draw counting line
    cv2.line(
        annotated_frame,
        (line_x, 0), (line_x, 540),
        (0, 0, 255), 2
    )

    # Display traffic statistics
    cv2.rectangle(
        annotated_frame,
        (10, 10), (350, 120),
        (0, 0, 0), -1
    )

    statistics = [
        f"Total vehicles: {len(counted_ids)}",
        f"Left to Right: {left_to_right}",
        f"Right to Left: {right_to_left}"
    ]

    for i, text in enumerate(statistics):

        cv2.putText(
            annotated_frame,
            text,
            (20, 40 + i * 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

    cv2.imshow("Intelligent Traffic Monitoring", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
