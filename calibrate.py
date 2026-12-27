#!/usr/bin/env python3
"""Camera intrinsics from a video of a chessboard with 9x6 inner corners.
Usage: python3 calibrate.py data.mov [FRAME_STEP]   (default 20; 60 is much faster)
"""
import sys
import cv2
import numpy as np

if len(sys.argv) < 2:
    sys.exit("Usage: python3 calibrate.py data.mov [FRAME_STEP]")

PATTERN = (9, 6)
STEP = int(sys.argv[2]) if len(sys.argv) > 2 else 20
obj = np.zeros((PATTERN[0] * PATTERN[1], 3), np.float32)
obj[:, :2] = np.mgrid[0:PATTERN[0], 0:PATTERN[1]].T.reshape(-1, 2)

cap = cv2.VideoCapture(sys.argv[1])
cap.set(cv2.CAP_PROP_ORIENTATION_AUTO, 0)
objs, pts, index, size = [], [], 0, None
while True:
    ok, frame = cap.read()
    if not ok:
        break
    index += 1
    if index % STEP:
        continue
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    size = gray.shape[::-1]
    found, c = cv2.findChessboardCorners(gray, PATTERN)
    if found:
        c = cv2.cornerSubPix(gray, c, (7, 7), (-1, -1),
                             (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001))
        objs.append(obj)
        pts.append(c)

cap.release()
print(f"board found in {len(pts)} views")
assert len(pts) >= 10, "too few views: record again, slower and better lit"
# drop the worst views over three rounds, keeping k3 fixed at zero
use = list(range(len(pts)))
for step in range(4):
    r = cv2.calibrateCameraExtended([objs[i] for i in use], [pts[i] for i in use],
                                    size, None, None, flags=cv2.CALIB_FIX_K3)
    rms, K, dist, errors = r[0], r[1], r[2], r[7].ravel()
    if step < 3:
        limit = max(np.percentile(errors, 80), 0.4)
        use = [i for i, e in zip(use, errors) if e < limit]
print(f"views used: {len(use)}")
fx, fy, cx, cy = K[0, 0], K[1, 1], K[0, 2], K[1, 2]
print(f"image size {size}, reprojection error {rms:.3f} px")
print(f"full size: fx={fx:.2f} fy={fy:.2f} cx={cx:.2f} cy={cy:.2f}")
print(f"640x480:   fx={fx/3:.2f} fy={fy/3:.2f} cx={cx/3:.2f} cy={cy/3:.2f}")
print("distortion k1 k2 p1 p2 k3:", np.round(dist.ravel(), 5).tolist())
