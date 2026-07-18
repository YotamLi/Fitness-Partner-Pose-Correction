from __future__ import annotations

import time
from typing import Optional, Tuple

import cv2
from PyQt5.QtCore import QMutex, QThread, QWaitCondition, pyqtSignal
from PyQt5.QtGui import QImage

from algorithm import PoseModule as pm
from thread.frame_utils import bgr_to_qimage


class MyVedioThread(QThread):
    frame_signal = pyqtSignal(QImage)
    angle_signal = pyqtSignal(object)
    status_signal = pyqtSignal(str)

    signal = frame_signal

    def __init__(self, img_name=None, img_type=None, angle_tuple: Tuple[int, int, int] = (23, 25, 27)):
        super().__init__()
        self.img_name = img_name
        self.img_type = img_type
        self.angle_tuple = angle_tuple
        self.angle: Optional[float] = None
        self.isPause = True
        self._running = False
        self.cond = QWaitCondition()
        self.mutex = QMutex()

    def set_angle_tuple(self, angle_tuple: Tuple[int, int, int]) -> None:
        self.angle_tuple = angle_tuple

    def pause(self) -> None:
        self.isPause = True

    def resume(self) -> None:
        self.isPause = False
        self.cond.wakeAll()

    def stop(self) -> None:
        self._running = False
        self.resume()

    def run(self) -> None:
        print("Video thread started")
        print("video path:", self.img_name)
        if not self.img_name:
            self.status_signal.emit("Please select a reference video first.")
            return

        cap = cv2.VideoCapture(self.img_name)
        if not cap.isOpened():
            print("Video open failed")
            self.status_signal.emit("Reference video failed to open. Check the path or codec.")
            return

        detector = None
        try:
            detector = pm.poseDetector()
            self.status_signal.emit("Reference video is playing. Pose detection is enabled.")
        except Exception as e:
            print("MediaPipe video init failed:", repr(e))
            self.status_signal.emit(f"Reference video is playing, but MediaPipe initialization failed: {e}")

        self._running = True
        self.isPause = False
        frame_count = 0

        while self._running:
            if self.isPause:
                self.mutex.lock()
                self.cond.wait(self.mutex)
                self.mutex.unlock()
                continue

            success, img = cap.read()
            if not success or img is None:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue

            frame_count += 1
            if frame_count % 60 == 0:
                print("Video frame:", frame_count, img.shape)

            img = cv2.resize(img, (960, 540))
            self.angle = None

            if detector is not None:
                try:
                    img = detector.findPose(img, True)
                    lmList = detector.findPosition(img, False)
                    if len(lmList) > max(self.angle_tuple):
                        self.angle = detector.findAngle(img, *self.angle_tuple, draw=True)
                except Exception as e:
                    print("Video MediaPipe/frame error:", repr(e))
                    self.status_signal.emit(f"Reference video is visible, but pose detection failed: {e}")
                    detector = None
                    self.angle = None

            self.angle_signal.emit(self.angle)
            self.frame_signal.emit(bgr_to_qimage(img))
            time.sleep(0.03)

        cap.release()
        print("Video released")
        self.status_signal.emit("Reference video stopped.")
