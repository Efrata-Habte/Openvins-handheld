#!/usr/bin/env python3
"""Build handheld/config from the EuRoC config and the app's calibration.json.
Usage: python3 handheld_setup.py RECORDING_FOLDER
"""
import json, os, re, shutil, sys

repo = os.path.dirname(os.path.abspath(__file__))
workspaces = [os.environ.get("OV_WS"), os.path.expanduser("~/ov_ws"), "/root/ws_ov"]
euroc = next((p for p in (f"{w}/src/open_vins/config/euroc_mav"
                          for w in workspaces if w) if os.path.isdir(p)), None)
assert euroc, "OpenVINS source not found: set OV_WS to its workspace"

cam = json.load(open(f"{sys.argv[1]}/calibration.json"))["cameras"][0]
assert (cam["imageWidth"], cam["imageHeight"]) == (1920, 1440)
intr = [cam[k] / 3 for k in ("focalLengthX", "focalLengthY",
                             "principalPointX", "principalPointY")]
# rotation is transposed to get camera-to-IMU; translation from the app
R = cam["imuToCamera"]
p = [-sum(R[j][i] * R[j][3] for j in range(3)) for i in range(3)]
T = [[R[0][i], R[1][i], R[2][i], p[i]] for i in range(3)] + [[0, 0, 0, 1]]

out = f"{repo}/handheld/config"
shutil.copytree(euroc, out, dirs_exist_ok=True)

with open(f"{out}/kalibr_imucam_chain.yaml", "w") as f:
    f.write("%YAML:1.0\n\ncam0:\n  T_imu_cam:\n")
    for row in T:
        f.write(f"    - {[float(v) for v in row]}\n")
    f.write("  cam_overlaps: []\n  camera_model: pinhole\n"
            "  distortion_coeffs: [0.0, 0.0, 0.0, 0.0]\n"
            "  distortion_model: radtan\n"
            f"  intrinsics: {intr}\n  resolution: [640, 480]\n"
            "  rostopic: /cam0/image_raw\n")

path = f"{out}/estimator_config.yaml"
text = open(path).read()
# the phone is already moving when recording starts, so the static
# initializer never succeeds: init_dyn_use is required
for key, value in {"use_stereo": "false", "max_cameras": "1",
                   "init_imu_thresh": "0.5",
                   "init_dyn_use": "true"}.items():
    text, n = re.subn(rf"(?m)^{key}:[ \t]*[^ \t#\n]+", f"{key}: {value}", text)
    assert n == 1, f"{key} not found"
open(path, "w").write(text)
print("intrinsics at 640x480:", [round(v, 2) for v in intr])