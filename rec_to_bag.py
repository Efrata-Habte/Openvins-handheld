#!/usr/bin/env python3
"""Spectacular Rec folder -> ROS 2 bag with /cam0/image_raw and /imu0.
Usage: python3 rec_to_bag.py RECORDING_FOLDER OUTPUT_BAG
"""
import json
import sys

import cv2
import rosbag2_py
from rclpy.serialization import serialize_message
from sensor_msgs.msg import Image, Imu

SIZE = (640, 480)   # from 1920x1440, so intrinsics scale by 1/3
KEEP = 2

if len(sys.argv) < 3:
    sys.exit("Usage: python3 rec_to_bag.py RECORDING_FOLDER OUTPUT_BAG")

src, out = sys.argv[1], sys.argv[2]
gyro, accel, frame_times = {}, {}, {}
with open(f"{src}/data.jsonl") as f:
    for line in f:
        d = json.loads(line)
        if "sensor" in d:
            kind, values = d["sensor"]["type"], d["sensor"]["values"]
            if kind == "gyroscope":
                gyro[d["time"]] = values
            elif kind == "accelerometer":
                accel[d["time"]] = values
        elif "frames" in d:
            frame_times[d["number"]] = d["time"]

writer = rosbag2_py.SequentialWriter()
writer.open(rosbag2_py.StorageOptions(uri=out, storage_id="sqlite3"),
            rosbag2_py.ConverterOptions("cdr", "cdr"))
# newer rosbag2 (Jazzy) requires a topic id; Humble does not accept one
extra = {"id": 0} if "id: int" in (rosbag2_py.TopicMetadata.__init__.__doc__ or "") else {}
for name, kind in (("/imu0", "sensor_msgs/msg/Imu"),
                   ("/cam0/image_raw", "sensor_msgs/msg/Image")):
    writer.create_topic(rosbag2_py.TopicMetadata(
        name=name, type=kind, serialization_format="cdr", **extra))


def write(topic, msg, t):
    ns = int(round(t * 1e9))
    msg.header.stamp.sec, msg.header.stamp.nanosec = divmod(ns, 10**9)
    writer.write(topic, serialize_message(msg), ns)


times = sorted(set(gyro) & set(accel))
for t in times:
    m = Imu()
    m.header.frame_id = "imu"
    w, a = m.angular_velocity, m.linear_acceleration
    w.x, w.y, w.z = map(float, gyro[t])
    a.x, a.y, a.z = map(float, accel[t])
    write("/imu0", m, t)

cap = cv2.VideoCapture(f"{src}/data.mov")
cap.set(cv2.CAP_PROP_ORIENTATION_AUTO, 0)
index = written = 0
while True:
    ok, frame = cap.read()
    if not ok:
        break
    if index % KEEP == 0 and index in frame_times:
        gray = cv2.resize(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), SIZE,
                          interpolation=cv2.INTER_AREA)
        m = Image()
        m.header.frame_id = "cam0"
        m.height, m.width = gray.shape
        m.encoding, m.step = "mono8", m.width
        m.data = gray.tobytes()
        write("/cam0/image_raw", m, frame_times[index])
        written += 1
    index += 1

cap.release()
print(f"IMU messages: {len(times)}, images: {written}, video frames: {index}")