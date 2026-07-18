"""
Camera Test Script

This script is used to verify whether OpenCV can access the local camera correctly.
It tests the available camera device, opens the camera stream, reads frames, and displays
a live preview window. This is mainly used for debugging camera permission, camera index,
and OpenCV backend issues before running the main application.
"""
import cv2

for i in range(5):
    print(f"Testing camera {i}...")
    cap = cv2.VideoCapture(i, cv2.CAP_AVFOUNDATION)

    opened = cap.isOpened()
    ret, frame = cap.read()

    print(f"camera {i}: opened={opened}, read={ret}")

    if ret:
        cv2.imshow(f"camera {i}", frame)
        cv2.waitKey(3000)
        cv2.destroyAllWindows()

    cap.release()