# CodeAlpha — Real-Time Object Detection & Tracking (Task 4)

A real-time computer vision web application built as **Task 4** of my **CodeAlpha Artificial Intelligence Internship**. The app combines **YOLOv8** object detection with **ByteTrack** multi-object tracking across live webcam feeds and uploaded video files, presented in a neobrutalist editorial HUD.

## Key Features
- **Live Webcam & Video Upload:** Stream directly from a webcam or upload `.mp4` video files for frame-by-frame analysis.
- **Persistent Object Tracking:** Assigns unique tracking IDs alongside class labels and confidence scores using `model.track(..., persist=True)`.
- **Live Telemetry Sidebar:** Displays real-time status, FPS, active object count, and tracked item confidence badges.
- **Neobrutalist UI:** High-contrast cream, ink-black, and vermilion interface with offset drop shadows.

## Tech Stack
- **Backend:** Python, Flask, OpenCV (`cv2`), Ultralytics YOLOv8
- **Frontend:** HTML5, CSS3, Vanilla JavaScript

## Setup & Run Locally
```bash
git clone [https://github.com/likhithasunkari-coder/CodeAlpha_ObjectDetectionAndTracking.git](https://github.com/likhithasunkari-coder/CodeAlpha_ObjectDetectionAndTracking.git)
cd CodeAlpha_ObjectDetectionAndTracking
pip install flask opencv-python ultralytics
python app.py
