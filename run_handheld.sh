#!/bin/bash
# OpenVINS + RViz on the phone recording. Then, in another terminal: ./play_bag.sh 1.0 data/bag
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
load_openvins
pkill -f run_subscribe_msckf; pkill -x rviz2
start_display
ros2 launch ov_msckf subscribe.launch.py \
  config_path:="$REPO/handheld/config/estimator_config.yaml" \
  max_cameras:=1 use_stereo:=false rviz_enable:=true
