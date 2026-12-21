
import cv2
from ultralytics import YOLO

model = YOLO("yolo11n.pt")
cap = cv2.VideoCapture("AML/c_18/14615869_3840_2160_24fps.mp4")

# Counting line
line_x = 480

previous_positions = {}
counted_ids = set()

# Counter for each vehicle type and direction
vehicle_counts = {
    name: {"L-R": 0, "R-L": 0}
    for name in ["car", "truck", "bus",
                 "bicycle", "motorcycle"]
}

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
        conf=0.20,
        imgsz=1280,

        verbose=False
    )

    annotated_frame = results[0].plot()

    if results[0].boxes.id is not None:

        boxes = results[0].boxes.xyxy.cpu().numpy()
        track_ids = results[0].boxes.id.int().cpu().tolist()
        class_ids = results[0].boxes.cls.int().cpu().tolist()

        for box, track_id, class_id in zip(
            boxes, track_ids, class_ids
        ):

            class_name = model.names[class_id]

            x1, y1, x2, y2 = box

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

                        vehicle_counts[class_name]["L-R"] += 1
                        counted_ids.add(track_id)

                    # Right to left
                    elif previous_x > line_x >= cx:

                        vehicle_counts[class_name]["R-L"] += 1
                        counted_ids.add(track_id)

            previous_positions[track_id] = cx

    # Draw counting line
    cv2.line(
        annotated_frame,
        (line_x, 0), (line_x, 539),
        (0, 0, 255), 2
    )

    # Statistics panel
    cv2.rectangle(
        annotated_frame,
        (10, 10), (420, 225),
        (0, 0, 0), -1
    )

    statistics = [
        f"Total vehicles: {len(counted_ids)}",
        "Vehicle         L-R   R-L   Total"
    ]

    for name, counts in vehicle_counts.items():

        lr = counts["L-R"]
        rl = counts["R-L"]

        statistics.append(
            f"{name:12} {lr:5} {rl:5} {lr+rl:5}"
        )

    for i, text in enumerate(statistics):

        cv2.putText(
            annotated_frame,
            text,
            (20, 35 + i * 28),
            cv2.FONT_HERSHEY_PLAIN,
            1.2,
            (0, 255, 0),
            1
        )

    cv2.imshow("Traffic Monitoring", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()

print("\nFinal Traffic Statistics:")

for name, counts in vehicle_counts.items():
    print(name, counts)
