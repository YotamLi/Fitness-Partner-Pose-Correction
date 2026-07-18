from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Tuple

import cv2
import mediapipe as mp


@dataclass(frozen=True)
class JointPreset:
    key: str
    name: str
    points: Tuple[int, int, int]
    description: str = "Keep all three target joint points visible. The system compares the angle between the reference video and the camera feed."


JOINT_PRESETS = {
    "left_shoulder": JointPreset("left_shoulder", "Left Shoulder", (12, 11, 13), "Make sure the left shoulder, right shoulder, and left elbow are visible."),
    "right_shoulder": JointPreset("right_shoulder", "Right Shoulder", (11, 12, 14), "Make sure the right shoulder, left shoulder, and right elbow are visible."),
    "left_elbow": JointPreset("left_elbow", "Left Elbow", (11, 13, 15), "Make sure the left shoulder, left elbow, and left wrist are visible."),
    "right_elbow": JointPreset("right_elbow", "Right Elbow", (12, 14, 16), "Make sure the right shoulder, right elbow, and right wrist are visible."),
    "left_hip": JointPreset("left_hip", "Left Hip", (11, 23, 25), "Make sure the left shoulder, left hip, and left knee are visible."),
    "right_hip": JointPreset("right_hip", "Right Hip", (12, 24, 26), "Make sure the right shoulder, right hip, and right knee are visible."),
    "left_knee": JointPreset("left_knee", "Left Knee", (23, 25, 27), "Make sure the left hip, left knee, and left ankle are visible."),
    "right_knee": JointPreset("right_knee", "Right Knee", (24, 26, 28), "Make sure the right hip, right knee, and right ankle are visible."),
    "left_ankle": JointPreset("left_ankle", "Left Ankle", (25, 27, 31), "Make sure the left knee, left ankle, and left toe are visible."),
    "right_ankle": JointPreset("right_ankle", "Right Ankle", (26, 28, 32), "Make sure the right knee, right ankle, and right toe are visible."),
}


class poseDetector:
    def __init__(
        self,
        mode: bool = False,
        upBody: bool = False,
        smooth: bool = True,
        detectionCon: float = 0.5,
        trackCon: float = 0.5,
    ):
        self.mode = mode
        self.upBody = upBody
        self.smooth = smooth
        self.detectionCon = detectionCon
        self.trackCon = trackCon

        self.mpDraw = mp.solutions.drawing_utils
        self.mpPose = mp.solutions.pose
        self.pose = self.mpPose.Pose(
            static_image_mode=self.mode,
            model_complexity=1,
            smooth_landmarks=self.smooth,
            enable_segmentation=False,
            min_detection_confidence=self.detectionCon,
            min_tracking_confidence=self.trackCon,
        )
        self.results = None
        self.lmList = []

    def findPose(self, img, draw: bool = True):
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.pose.process(imgRGB)
        if self.results and self.results.pose_landmarks and draw:
            self.mpDraw.draw_landmarks(
                img,
                self.results.pose_landmarks,
                self.mpPose.POSE_CONNECTIONS,
            )
        return img

    def findPosition(self, img, draw: bool = True):
        self.lmList = []
        if self.results and self.results.pose_landmarks:
            h, w, _ = img.shape
            for idx, lm in enumerate(self.results.pose_landmarks.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                self.lmList.append([idx, cx, cy])
                if draw:
                    cv2.circle(img, (cx, cy), 5, (255, 0, 0), cv2.FILLED)
        return self.lmList

    def findAngle(self, img, p1: int, p2: int, p3: int, draw: bool = True):
        if len(self.lmList) <= max(p1, p2, p3):
            return None

        x1, y1 = self.lmList[p1][1:]
        x2, y2 = self.lmList[p2][1:]
        x3, y3 = self.lmList[p3][1:]

        angle = math.degrees(
            math.atan2(y3 - y2, x3 - x2)
            - math.atan2(y1 - y2, x1 - x2)
        )
        angle = abs(angle)
        if angle > 180:
            angle = 360 - angle

        if draw:
            cv2.line(img, (x1, y1), (x2, y2), (255, 255, 255), 3)
            cv2.line(img, (x3, y3), (x2, y2), (255, 255, 255), 3)
            for x, y in ((x1, y1), (x2, y2), (x3, y3)):
                cv2.circle(img, (x, y), 8, (0, 0, 255), cv2.FILLED)
                cv2.circle(img, (x, y), 12, (0, 0, 255), 2)
            cv2.putText(
                img,
                str(int(angle)),
                (x2 - 40, y2 + 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 255),
                2,
            )
        return angle
