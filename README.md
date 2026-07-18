# Fitness Partner

Fitness Partner is a rebuilt and enhanced version of a pose-based fitness correction project. It uses MediaPipe Pose to detect 33 human body keypoints, OpenCV to read reference videos and live camera frames, and PyQt5 to provide a desktop user interface for real-time joint-angle comparison and feedback.

## Features

- Complete project structure: `algorithm / thread / ui / image / main.py`.
- Modern PyQt5 desktop interface with a clean light theme.
- Reference video panel and live camera panel.
- Selectable target joints: shoulder, elbow, hip, knee, and ankle.
- Real-time reference angle, camera angle, similarity score, and progress bar.
- Action feedback with levels such as Excellent, Good, Adjust, and Mismatch.
- Session statistics: average score, best score, and processed frame count.
- Threaded video/camera processing with pause, resume, and stop support.

## Demo Results

The system was tested using a reference exercise video and a live camera feed. After selecting a target joint, the application detects human pose landmarks from both sources, calculates the selected joint angle in real time, and compares the user's movement with the reference movement.

The demo interface displays the following information:

- **Similarity Score**: The overall matching score between the reference pose and the live camera pose. A higher score means the user's selected joint angle is closer to the reference movement.
- **Status**: A qualitative feedback label based on the similarity score, such as excellent, good, needs adjustment, or mismatch.
- **Ref Angle**: The joint angle calculated from the reference video. This represents the target angle that the user is trying to follow.
- **Cam Angle**: The joint angle calculated from the live camera feed. This represents the user's current movement angle.
- **Average**: The average similarity score across the current analysis session.
- **Best**: The highest similarity score achieved during the current session.
- **Frames**: The number of analysed frames used to update the score and feedback.

In the current implementation, the similarity score is mainly based on the angle difference between the selected joint in the reference video and the live camera feed. For example, when elbow detection is selected, the system compares the shoulder-elbow-wrist angle from the reference video with the same angle from the live camera. If the angle difference is small, the similarity score increases; if the difference is large, the system provides correction feedback.

The system also includes a fallback mechanism. If the selected joint is not fully visible, the application continues displaying the video and camera streams, but the angle and similarity score may not update until the required landmarks are detected again. For example, elbow detection requires the shoulder, elbow, and wrist to be visible, while knee detection requires the hip, knee, and ankle to be visible.

## Demo Screenshot

### High Similarity Example

![High Similarity Demo](assets/demo_high_similarity.png)

### Low Similarity Example

![Low Similarity Demo](assets/demo_low_similarity.png)

## Project Structure

```text
Fitness_Partner/
├── algorithm/
│   ├── PoseModule.py
│   ├── scoring.py
│   └── session_stats.py
├── thread/
│   ├── camera.py
│   ├── check.py
│   ├── frame_utils.py
│   └── vedio.py
├── ui/
│   └── window.py
├── image/
├── scripts/
│   └── smoke_test.py
├── main.py
├── requirements.txt
└── README.md
```

## Environment and Cross-Platform Notes

This project is recommended to run with **Python 3.10**. During testing, Python 3.13 caused compatibility issues with MediaPipe, especially because newer MediaPipe versions may not support the legacy `mp.solutions` API used in this project. The recommended dependency versions are `mediapipe==0.10.14`, `opencv-python==4.9.0.80`, `numpy==1.26.4`, and `PyQt5`.

The project can run on both Windows and macOS, but camera access may behave differently across systems. On Windows, `cv2.VideoCapture(0)` usually works for a built-in or USB camera. On macOS, camera permission must be enabled in `System Settings → Privacy & Security → Camera` for Terminal, Visual Studio Code, or Python. macOS may also require OpenCV to use the AVFoundation backend, such as `cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)`.

If the camera opens but no pose is detected, make sure the selected joint is fully visible in the camera frame. For example, elbow detection requires the shoulder, elbow, and wrist to be visible, while knee detection requires the hip, knee, and ankle to be visible. If a reference video cannot be displayed, converting it to a standard MP4 format with H.264 encoding is recommended.

## How to Use

1. Click **Load Ref** and select a reference exercise video (user-selectable).
2. Click **Open Cam** to start the live camera feed.
3. Choose a target joint from the **Joint** dropdown, such as Left Knee or Right Elbow.
4. Keep the selected joint fully visible in the camera frame.
5. Click **Analyze** to start similarity scoring.
6. Watch the angle values, score, and feedback message at the bottom.

## Keypoint Reference

MediaPipe Pose uses 33 body keypoints. Common joint-angle combinations used in this project are:

| Joint | Points | Meaning |
|---|---:|---|
| Left Elbow | 11, 13, 15 | Left shoulder - left elbow - left wrist |
| Right Elbow | 12, 14, 16 | Right shoulder - right elbow - right wrist |
| Left Hip | 11, 23, 25 | Left shoulder - left hip - left knee |
| Right Hip | 12, 24, 26 | Right shoulder - right hip - right knee |
| Left Knee | 23, 25, 27 | Left hip - left knee - left ankle |
| Right Knee | 24, 26, 28 | Right hip - right knee - right ankle |

## Future Improvements

- Add full exercise templates such as squats, curls, and jumping jacks.
- Use multi-joint weighted scoring instead of a single-joint comparison.
- Add repetition counting.
- Export session reports to CSV.
- Add voice feedback.
- Rebuild the pose module with MediaPipe Tasks, MoveNet, or another modern pose-estimation backend.
