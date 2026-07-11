import cv2
import numpy as np
import utils

def nothing(_): pass

def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Could not open camera.")
        return

    cv2.namedWindow("Calibrate")
    cv2.createTrackbar("H min", "Calibrate", 0, 179, nothing)
    cv2.createTrackbar("H max", "Calibrate", 10, 179, nothing)
    cv2.createTrackbar("S min", "Calibrate", 120, 255, nothing)
    cv2.createTrackbar("S max", "Calibrate", 255, 255, nothing)
    cv2.createTrackbar("V min", "Calibrate", 70, 255, nothing)
    cv2.createTrackbar("V max", "Calibrate", 255, 255, nothing)

    print("Adjust sliders, press S to save, Q to quit.")

    while True:
        ret, frame = cap.read()
        if not ret: break
        frame = cv2.flip(frame, 1)
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        hmin = cv2.getTrackbarPos("H min", "Calibrate")
        hmax = cv2.getTrackbarPos("H max", "Calibrate")
        smin = cv2.getTrackbarPos("S min", "Calibrate")
        smax = cv2.getTrackbarPos("S max", "Calibrate")
        vmin = cv2.getTrackbarPos("V min", "Calibrate")
        vmax = cv2.getTrackbarPos("V max", "Calibrate")

        lower = np.array([hmin, smin, vmin], dtype=np.uint8)
        upper = np.array([hmax, smax, vmax], dtype=np.uint8)

        mask = cv2.inRange(hsv, lower, upper)
        cv2.imshow("Mask", mask)
        cv2.imshow("Frame", frame)

        key = cv2.waitKey(1) & 0xFF
        if key in (ord('q'), 27): break
        if key in (ord('s'), ord('S')):
            utils.save_hsv_ranges("hsv.json", [(lower, upper)])
            print("Saved HSV range to hsv.json")

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
