from ultralytics import YOLO
import cv2

# Load YOLOv8 pretrained model
model = YOLO("yolov8n.pt")  # nano model, fast

cap = cv2.VideoCapture("traffic.mp4")
vehicle_count = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    results = model(frame)  # detect
    annotated = results[0].plot()

    # Count cars/trucks/buses/motorbikes
    for box in results[0].boxes:
        cls = int(box.cls[0])
        label = model.names[cls]
        if label in ["car", "bus", "truck", "motorbike"]:
            vehicle_count += 1

    # Add exit instruction on video
    cv2.putText(annotated, "Press Q or ESC to Exit",
                (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
                1, (0, 0, 255), 2, cv2.LINE_AA)

    cv2.imshow("Traffic Detection", annotated)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('q') or key == 27:  # 27 = ESC
        break

cap.release()
cv2.destroyAllWindows()
print("Total vehicles detected:", vehicle_count)
