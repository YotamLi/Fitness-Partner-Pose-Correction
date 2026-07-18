from __future__ import annotations

import time
from typing import Optional

from PyQt5.QtCore import QThread, pyqtSignal

from algorithm.scoring import ScoreResult, compare_angles


class MyCheckThread(QThread):
    result_signal = pyqtSignal(object)
    signal = pyqtSignal(int)  # legacy score-only signal

    def __init__(self, vedio_thread=None, camera_thread=None, joint_name: str = "Joint"):
        super().__init__()
        self.vedio_thread = vedio_thread
        self.camera_thread = camera_thread
        self.joint_name = joint_name
        self.isPause = True
        self._running = False

    def configure(self, vedio_thread, camera_thread, joint_name: str) -> None:
        self.vedio_thread = vedio_thread
        self.camera_thread = camera_thread
        self.joint_name = joint_name

    def pause(self) -> None:
        self.isPause = True

    def resume(self) -> None:
        self.isPause = False

    def stop(self) -> None:
        self._running = False
        self.resume()

    def run(self) -> None:
        self._running = True
        self.isPause = False
        while self._running:
            if self.isPause:
                time.sleep(0.05)
                continue
            reference_angle: Optional[float] = getattr(self.vedio_thread, "angle", None)
            user_angle: Optional[float] = getattr(self.camera_thread, "angle", None)
            result: ScoreResult = compare_angles(reference_angle, user_angle, self.joint_name)
            self.result_signal.emit(result)
            self.signal.emit(result.score)
            time.sleep(0.08)
