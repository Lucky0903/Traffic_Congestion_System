# cv/detector.py
import os, json, time, argparse
from pathlib import Path
import cv2
from ultralytics import YOLO

# Paths (make them work no matter where you run from)
BASE_DIR = Path(__file__).resolve().parents[1]   # .../TrafficControl
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--source", default="0",
                   help="0 for webcam, or path to a video file e.g. ../data/traffic.mp4")
    p.add_argument("--conf", type=float, default=0.25, help="confidence threshold")
    return p.parse_args()

def to_int_if_digit(s):
    try:
        return int(s)
    except ValueError:
        return s

def main():
    args = parse_args()

    # Load YOLOv8 (small & fast)
    model = YOLO("yolov8n.pt")

    # Open video source (webcam if '0')
    source = to_int_if_digit(args.source)
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        print("Could not open source. If using webcam, try --source 0. If using a video, give the correct path.")
        return

    allowed = {"car", "truck", "bus", "motorcycle", "bicycle"}  # what we count
    metrics_path = DATA_DIR / "metrics.json"
    frame_path = DATA_DIR / "latest.jpg"

    print("Running YOLO. Press 'q' on the video window to quit.")
    while True:
        ok, frame = cap.read()
        if not ok:
            print("End of stream or camera not providing frames.")
            break

        # Run detection
        results = model.predict(frame, conf=args.conf, verbose=False)
        r = results[0]

        # Count vehicles we care about
        counts = {}
        for c in r.boxes.cls.tolist():
            name = model.names[int(c)]
            if name in allowed:
                counts[name] = counts.get(name, 0) + 1

        # Save annotated frame + counts
        annotated = r.plot()
        cv2.imwrite(str(frame_path), annotated)
        with open(metrics_path, "w") as f:
            json.dump({"ts": time.time(), "counts": counts}, f)

        # Show a live window (optional)
        cv2.imshow("YOLO Traffic Detection (press q to quit)", annotated)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("Stopped. Last snapshot and metrics are in the data/ folder.")

if _name_ == "_main_":
    main()