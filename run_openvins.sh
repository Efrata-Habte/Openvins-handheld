#!/bin/bash
# OpenVINS + RViz on EuRoC V1_01_easy. Then, in another terminal: ./play_bag.sh
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
load_openvins
# stop leftovers from earlier runs
stop_old_runs
start_display
ros2 launch ov_msckf subscribe.launch.py config:=euroc_mav rviz_enable:=true
