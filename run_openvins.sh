#!/bin/bash
# OpenVINS + RViz on EuRoC V1_01_easy. Then, in another terminal: ./play_bag.sh
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
load_openvins
# stop leftovers from earlier runs
pkill -f run_subscribe_msckf; pkill -x rviz2; pkill -f "ros2 bag play"
start_display
ros2 launch ov_msckf subscribe.launch.py config:=euroc_mav rviz_enable:=true
