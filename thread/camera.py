from __future__ import annotations

import sys
import time
from typing import Optional, Tuple

import cv2
from PyQt5.QtCore import QMutex, QThread, QWaitCondition, pyqtSignal
from PyQt5.QtGui import QImage

from algorithm import PoseModule as pm
from thread.frame_utils import bgr_to_qimage


class MyCameraThread(QThread):
    frame_signal = pyqtSignal(QImage)
    angle_signal = pyqtSignal(object)
    status_signal = pyqtSignal(str)

    signal = frame_signal

    def __init__(self, angle_tuple: Tuple[int, int, int] = (23, 25, 27), camera_index: int = 0):
        super().__init__()
        self.angle_tuple = angle_tuple
        self.camera_index = camera_index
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

    def _open_camera(self):
        if sys.platform == "darwin":
            cap = cv2.VideoCapture(self.camera_index, cv2.CAP_AVFOUNDATION)
        else:
            cap = cv2.VideoCapture(self.camera_index)
        return cap

    def run(self) -> None:
        print("Camera thread started")
        cap = self._open_camera()
        if not cap.isOpened():
            print("Camera open failed")
            self.status_signal.emit("Camera failed to open. Check permission or device index.")
            return

        detector = None
        try:
            detector = pm.poseDetector()
            self.status_signal.emit("Camera is running. Pose detection is enabled.")
        except Exception as e:
            print("MediaPipe camera init failed:", repr(e))
            self.status_signal.emit(f"Camera is running, but MediaPipe initialization failed: {e}")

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
                print("Camera read failed")
                self.status_signal.emit("Camera frame read failed.")
                break

            frame_count += 1
            if frame_count % 60 == 0:
                print("Camera frame:", frame_count, img.shape)

            img = cv2.flip(img, 1)
            img = cv2.resize(img, (960, 540))
            self.angle = None

            if detector is not None:
                try:
                    img = detector.findPose(img, True)
                    lmList = detector.findPosition(img, False)
                    if len(lmList) > max(self.angle_tuple):
                        self.angle = detector.findAngle(img, *self.angle_tuple, draw=True)
                except Exception as e:
                    print("Camera MediaPipe/frame error:", repr(e))
                    self.status_signal.emit(f"Camera feed is visible, but pose detection failed: {e}")
                    detector = None
                    self.angle = None

            self.angle_signal.emit(self.angle)
            self.frame_signal.emit(bgr_to_qimage(img))
            time.sleep(0.03)

        cap.release()
        print("Camera released")
        self.status_signal.emit("Camera stopped.")
