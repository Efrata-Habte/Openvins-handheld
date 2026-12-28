#!/usr/bin/env python3
"""Save /ov_msckf/poseimu in TUM format and print the end-point error."""
import math
import rclpy
from geometry_msgs.msg import PoseWithCovarianceStamped as Pose

rclpy.init()
node = rclpy.create_node("pose_logger")
out = open("handheld/trajectory_tum.txt", "w")
first, length, last = None, 0.0, None


def save(m):
    global first, last, length
    p, q = m.pose.pose.position, m.pose.pose.orientation
    t = m.header.stamp.sec + m.header.stamp.nanosec * 1e-9
    out.write(f"{t:.9f} {p.x} {p.y} {p.z} {q.x} {q.y} {q.z} {q.w}\n")
    out.flush()
    xyz = (p.x, p.y, p.z)
    first = first or xyz
    length += math.dist(last, xyz) if last else 0.0
    last = xyz


node.create_subscription(Pose, "/ov_msckf/poseimu", save, 1000)
try:
    rclpy.spin(node)
except KeyboardInterrupt:
    pass
finally:
    out.close()
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()
if first:
    print(f"path length {length:.2f} m, end-point error {math.dist(first, last):.3f} m")
else:
    print("no poses received")
