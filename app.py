import os
import threading
import time
import cv2
from flask import Flask, Response, jsonify, render_template, request
from ultralytics import YOLO

app = Flask(__name__)


model = YOLO("yolov8n.pt")

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

stream_lock = threading.Lock()
camera = None
current_source = None 
is_streaming = False
latest_stats = {
    "status": "IDLE",
    "source": "None",
    "fps": 0.0,
    "active_objects": 0,
    "detections": [],
}


def release_camera():
  global camera, is_streaming
  if camera is not None:
    camera.release()
    camera = None
  is_streaming = False


def generate_frames():
  global camera, is_streaming, latest_stats
  prev_time = time.time()

  while True:
    with stream_lock:
      if not is_streaming or camera is None:
        break
      ret, frame = camera.read()
      if not ret:
        if isinstance(current_source, str):
          camera.set(cv2.CAP_PROP_POS_FRAMES, 0)
          continue
        else:
          latest_stats["status"] = "DISCONNECTED"
          break

    results = model.track(frame, persist=True, conf=0.35, verbose=False)
    annotated = results[0].plot(line_width=2, font_size=12)

    detections = []
    boxes = results[0].boxes
    if boxes is not None and len(boxes) > 0:
      for box in boxes:
        cls_id = int(box.cls[0])
        label = model.names.get(cls_id, f"Class {cls_id}")
        conf = round(float(box.conf[0]) * 100, 1)
        track_id = int(box.id[0]) if box.id is not None else None
        detections.append({
            "id": track_id,
            "label": label,
            "confidence": conf,
        })

    now = time.time()
    fps = round(1.0 / max(now - prev_time, 1e-6), 1)
    prev_time = now

    with stream_lock:
      latest_stats = {
          "status": "TRACKING",
          "source": (
              "Webcam (Live)"
              if current_source == 0
              else os.path.basename(str(current_source))
          ),
          "fps": fps,
          "active_objects": len(detections),
          "detections": detections[:12],
      }

    success, buffer = cv2.imencode(
        ".jpg", annotated, [cv2.IMWRITE_JPEG_QUALITY, 80]
    )
    if not success:
      continue

    yield (
        b"--frame\r\n"
        b"Content-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n"
    )


@app.route("/")
def index():
  return render_template("index.html")


@app.route("/start_webcam", methods=["POST"])
def start_webcam():
  global camera, current_source, is_streaming, latest_stats
  with stream_lock:
    release_camera()
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
      return jsonify({"error": "Could not access webcam."}), 400
    camera = cap
    current_source = 0
    is_streaming = True
    latest_stats = {
        "status": "STARTING",
        "source": "Webcam (Live)",
        "fps": 0.0,
        "active_objects": 0,
        "detections": [],
    }
  return jsonify({"ok": True, "source": "webcam"})


@app.route("/upload_video", methods=["POST"])
def upload_video():
  global camera, current_source, is_streaming, latest_stats
  if "file" not in request.files:
    return jsonify({"error": "No file uploaded."}), 400
  file = request.files["file"]
  if not file.filename:
    return jsonify({"error": "Empty filename."}), 400

  save_path = os.path.join(UPLOAD_FOLDER, file.filename)
  file.save(save_path)

  with stream_lock:
    release_camera()
    cap = cv2.VideoCapture(save_path)
    if not cap.isOpened():
      return jsonify({"error": "Could not open uploaded video."}), 400
    camera = cap
    current_source = save_path
    is_streaming = True
    latest_stats = {
        "status": "STARTING",
        "source": file.filename,
        "fps": 0.0,
        "active_objects": 0,
        "detections": [],
    }
  return jsonify({"ok": True, "source": file.filename})


@app.route("/stop_stream", methods=["POST"])
def stop_stream():
  global latest_stats
  with stream_lock:
    release_camera()
    latest_stats = {
        "status": "IDLE",
        "source": "None",
        "fps": 0.0,
        "active_objects": 0,
        "detections": [],
    }
  return jsonify({"ok": True})


@app.route("/video_feed")
def video_feed():
  return Response(
      generate_frames(),
      mimetype="multipart/x-mixed-replace; boundary=frame",
  )


@app.route("/stats")
def stats():
  with stream_lock:
    return jsonify(latest_stats)


if __name__ == "__main__":
  app.run(debug=False, port=5003, threaded=True)