import cv2
import numpy as np
import time
import os
import utils

# ---------- Settings ----------
CAMERA_INDEX = 0          # Change if your webcam isn't at index 0
BACKGROUND_FRAMES = 60    # Number of frames to build a stable background
SAVE_HSV_JSON = "hsv.json"
USE_VIDEO_FILE = False    # Set to True to process a video instead of webcam
VIDEO_PATH = "sample_video.mp4"
OUTPUT_PATH = "output.mp4"

# Default: robust RED ranges
DEFAULT_RED_RANGES = [
    (np.array([0, 120, 70], dtype=np.uint8),   np.array([10, 255, 255], dtype=np.uint8)),
    (np.array([170, 120, 70], dtype=np.uint8), np.array([180, 255, 255], dtype=np.uint8)),
]

def get_capture():
    if USE_VIDEO_FILE and os.path.exists(VIDEO_PATH):
        return cv2.VideoCapture(VIDEO_PATH)
    cap = cv2.VideoCapture(CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    return cap

def build_background(cap, frames=BACKGROUND_FRAMES):
    print("[*] Capturing background... step out of frame!")
    collected = []
    for _ in range(frames):
        ret, frame = cap.read()
        if not ret: 
            continue
        frame = cv2.flip(frame, 1)
        collected.append(frame)
        cv2.imshow("Invisibility Cloak", frame)
        cv2.waitKey(1)
    bg = np.median(np.stack(collected, axis=0), axis=0).astype(np.uint8)
    print("[*] Background captured.")
    return bg

def get_hsv_ranges():
    ranges = utils.load_hsv_ranges(SAVE_HSV_JSON)
    return ranges if ranges else DEFAULT_RED_RANGES

def main():
    cap = get_capture()
    if not cap.isOpened():
        print("ERROR: Could not open camera/video.")
        return

    time.sleep(1.0)
    background = None
    writer = None
    recording = False
    hsv_ranges = get_hsv_ranges()

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.flip(frame, 1)
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        mask_total = None
        for lower, upper in hsv_ranges:
            m = cv2.inRange(hsv, lower, upper)
            mask_total = m if mask_total is None else cv2.bitwise_or(mask_total, m)

        mask_total = cv2.morphologyEx(mask_total, cv2.MORPH_OPEN, np.ones((3,3), np.uint8), iterations=2)
        mask_total = cv2.dilate(mask_total, np.ones((3,3), np.uint8), iterations=1)

        inv_mask = cv2.bitwise_not(mask_total)

        if background is None:
            preview = frame.copy()
            cv2.putText(preview, "Press 'C' to capture background", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,0), 3, cv2.LINE_AA)
            cv2.imshow("Invisibility Cloak", preview)
        else:
            res1 = cv2.bitwise_and(frame, frame, mask=inv_mask)
            res2 = cv2.bitwise_and(background, background, mask=mask_total)
            final = cv2.addWeighted(res1, 1, res2, 1, 0)

            cv2.imshow("Invisibility Cloak", final)

            if recording:
                if writer is None:
                    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
                    h, w = final.shape[:2]
                    writer = cv2.VideoWriter(OUTPUT_PATH, fourcc, 30.0, (w, h))
                writer.write(final)

        key = cv2.waitKey(1) & 0xFF
        if key in (ord('q'), 27):
            break
        elif key in (ord('c'), ord('C')):
            background = build_background(cap, BACKGROUND_FRAMES)
        elif key in (ord('r'), ord('R')) and background is not None:
            recording = not recording
            if not recording and writer is not None:
                writer.release()
                writer = None
                print(f"Saved recording to {OUTPUT_PATH}")

    if writer is not None:
        writer.release()
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
