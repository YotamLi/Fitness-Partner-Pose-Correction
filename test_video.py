"""
Video Test Script

This script is used to verify whether OpenCV can open and read a reference video file correctly.
It checks whether the video path exists, whether the video can be opened, and whether the first
frame can be read successfully. This is mainly used for debugging video path or codec issues
before loading the video into the main application.
"""
import cv2
import os

video_path = "demo.mp4"

print("exists:", os.path.exists(video_path))
print("abs path:", os.path.abspath(video_path))

cap = cv2.VideoCapture(video_path)

print("opened:", cap.isOpened())

ret, frame = cap.read()
print("read first frame:", ret)

if ret:
    print("frame shape:", frame.shape)
    cv2.imshow("test video", frame)
    cv2.waitKey(3000)
    cv2.destroyAllWindows()

cap.release()