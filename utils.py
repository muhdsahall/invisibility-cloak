import json, os
import numpy as np

def save_hsv_ranges(path, ranges):
    data = {"ranges": [{"lower": list(map(int, lo)), "upper": list(map(int, up))} for lo, up in ranges]}
    with open(path, "w") as f:
        json.dump(data, f, indent=2)

def load_hsv_ranges(path):
    if os.path.exists(path):
        with open(path, "r") as f:
            data = json.load(f)
        ranges = []
        for r in data.get("ranges", []):
            lo = np.array(r["lower"], dtype=np.uint8)
            up = np.array(r["upper"], dtype=np.uint8)
            ranges.append((lo, up))
        return ranges
    return None

def available_cameras(max_index=5):
    import cv2
    found = []
    for i in range(max_index + 1):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            found.append(i)
            cap.release()
    return found
