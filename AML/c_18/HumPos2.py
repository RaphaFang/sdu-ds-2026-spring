
import cv2
import numpy as np
from ultralytics import YOLO

# Load pretrained pose estimation model
model = YOLO("yolo11n-pose.pt")

# Video source: webcam or recorded video
cap = cv2.VideoCapture(0)
# cap = cv2.VideoCapture("exercise.mp4")


# ==========================================
# Calculate joint angle
# ==========================================

def calculate_angle(a, b, c):

    ba = np.array(a) - np.array(b)
    bc = np.array(c) - np.array(b)

    denominator = np.linalg.norm(ba) * np.linalg.norm(bc)

    if denominator == 0:
        return None

    cosine = np.dot(ba, bc) / denominator

    angle = np.arccos(np.clip(cosine, -1, 1))

    return np.degrees(angle)


# ==========================================
# Initialize counters and states
# ==========================================

left_counter = 0
right_counter = 0

left_stage = None
right_stage = None


# ==========================================
# Process video
# ==========================================

while cap.isOpened():

    success, frame = cap.read()

    if not success:
        break

    frame = cv2.resize(frame, (960, 540))

    # Human pose estimation
    results = model.predict(frame, verbose=False)

    annotated_frame = results[0].plot()

    left_angle = None
    right_angle = None

    # Check if a person is detected
    if results[0].keypoints is not None:

        keypoints = results[0].keypoints.xy.cpu().numpy()
        confidence = results[0].keypoints.conf.cpu().numpy()

        if len(keypoints) > 0:

            # Select first detected person
            person = keypoints[0]
            scores = confidence[0]

            # ==============================
            # Left arm
            # ==============================

            if min(scores[5], scores[7], scores[9]) > 0.5:

                left_shoulder = person[5]
                left_elbow = person[7]
                left_wrist = person[9]

                left_angle = calculate_angle(
                    left_shoulder,
                    left_elbow,
                    left_wrist
                )

                if left_angle is not None:

                    if left_angle > 160:
                        left_stage = "down"

                    elif left_angle < 45 and left_stage == "down":
                        left_stage = "up"
                        left_counter += 1

                    # Display angle next to elbow
                    cv2.putText(
                        annotated_frame,
                        f"{left_angle:.0f}",
                        tuple(left_elbow.astype(int)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 255),
                        2
                    )

            # ==============================
            # Right arm
            # ==============================

            if min(scores[6], scores[8], scores[10]) > 0.5:

                right_shoulder = person[6]
                right_elbow = person[8]
                right_wrist = person[10]

                right_angle = calculate_angle(
                    right_shoulder,
                    right_elbow,
                    right_wrist
                )

                if right_angle is not None:

                    if right_angle > 160:
                        right_stage = "down"

                    elif right_angle < 45 and right_stage == "down":
                        right_stage = "up"
                        right_counter += 1

                    # Display angle next to elbow
                    cv2.putText(
                        annotated_frame,
                        f"{right_angle:.0f}",
                        tuple(right_elbow.astype(int)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 255),
                        2
                    )

    # ======================================
    # Statistics panel
    # ======================================

    cv2.rectangle(
        annotated_frame,
        (10, 10), (340, 220),
        (0, 0, 0), -1
    )

    left_text = f"{left_angle:.1f}" if left_angle is not None else "N/A"
    right_text = f"{right_angle:.1f}" if right_angle is not None else "N/A"

    statistics = [
        "AI FITNESS COACH",
        f"Left repetitions: {left_counter}",
        f"Right repetitions: {right_counter}",
        f"Left angle: {left_text}",
        f"Right angle: {right_text}",
        f"Left state: {left_stage}",
        f"Right state: {right_stage}"
    ]

    for i, text in enumerate(statistics):

        cv2.putText(
            annotated_frame,
            text,
            (20, 35 + i * 27),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 0),
            2
        )

    cv2.imshow("AI Fitness Coach", annotated_frame)

    key = cv2.waitKey(1) & 0xFF

    # Quit
    if key == ord("q"):
        break

    # Reset counters
    if key == ord("r"):
        left_counter = 0
        right_counter = 0
        left_stage = None
        right_stage = None

cap.release()
cv2.destroyAllWindows()

print("Final exercise statistics:")
print("Left arm repetitions:", left_counter)
print("Right arm repetitions:", right_counter)
