# cv/detector.py
# cv/detector.py
import cv2
import json
import os
import sys
import time
import numpy as np
import streamlit as st
from ultralytics import YOLO

# Load YOLO model (tiny version for speed)
model = YOLO("yolov8n.pt")

# Classes we care about
VEHICLE_CLASSES = ["car", "bus", "truck", "motorbike", "bicycle"]

# Create data folder if not exists
os.makedirs("data", exist_ok=True)

cap = None  # global webcam object


def count_vehicles(result):
    """Count vehicles from YOLO detection result."""
    counts = {cls: 0 for cls in VEHICLE_CLASSES}
    for cls_id in result.boxes.cls.tolist():
        name = model.names[int(cls_id)]
        if name in counts:
            counts[name] += 1
    counts["total"] = sum(counts.values())
    return counts


def save_outputs(annotated_frame, counts):
    """Save results to data/ folder."""
    cv2.imwrite("data/latest.jpg", annotated_frame)

    if counts["total"] == 0:
        decision = "No traffic - Keep RED"
    elif counts["total"] < 5:
        decision = "Low traffic - Short GREEN"
    else:
        decision = "High traffic - Long GREEN"

    payload = {
        "timestamp": time.time(),
        **counts,
        "decision": decision
    }

    with open("data/metrics.json", "w") as f:
        json.dump(payload, f, indent=4)

    print("✅ Saved outputs:", payload)


def run_on_image(path):
    """Run YOLO on a single image (from file path)."""
    img = cv2.imread(path)
    if img is None:
        print(f"❌ Could not read image: {path}")
        return
    results = model(img)
    r = results[0]
    counts = count_vehicles(r)
    annotated = r.plot()
    save_outputs(annotated, counts)


def run_on_camera():
    """Run YOLO on webcam continuously (terminal use)."""
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Could not open webcam")
        return

    print("▶ Live detection running... Press Ctrl+C in terminal to stop.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        results = model(frame)
        r = results[0]
        counts = count_vehicles(r)
        annotated = r.plot()
        save_outputs(annotated, counts)

        cv2.imshow("YOLO Live Detection", annotated)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


# -----------------------------
# 🔽 Extra functions for dashboard
# -----------------------------
def start_webcam_detection():
    """Run webcam detection inside Streamlit dashboard."""
    global cap
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        st.error("❌ Could not open webcam.")
        return

    stframe = st.empty()
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        results = model(frame, stream=True)
        for r in results:
            for box in r.boxes:
                b = box.xyxy[0].cpu().numpy().astype(int)
                cls = int(box.cls[0])
                label = model.names[cls]
                cv2.rectangle(frame, (b[0], b[1]), (b[2], b[3]), (0, 255, 0), 2)
                cv2.putText(frame, label, (b[0], b[1] - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        stframe.image(frame, channels="BGR")

def stop_webcam_detection():
    """Stop webcam safely."""
    global cap
    if cap is not None and cap.isOpened():
        cap.release()
    cv2.destroyAllWindows()
    st.success("✅ Webcam stopped.")

def detect_on_image(uploaded_file):
    """Run YOLO on an uploaded image inside Streamlit dashboard."""
    file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
    img = cv2.imdecode(file_bytes, 1)

    results = model(img)
    annotated = results[0].plot()

    st.image(annotated, channels="BGR")


# -----------------------------
# CLI entry point
# -----------------------------
if __name__ == "_main_":
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
        run_on_image(image_path)
    else:
        run_on_camera()