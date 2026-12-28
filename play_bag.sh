#!/bin/bash
# Usage: ./play_bag.sh [RATE] [BAG]   (defaults: 0.3, EuRoC V1_01_easy)
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
BAG="$2"
if [ -z "$BAG" ]; then
  for d in "$HOME/datasets/euroc/V1_01_easy_ros2" /root/data/V1_01_easy_ros2; do
    [ -d "$d" ] && BAG="$d" && break
  done
fi
[ -e "$BAG" ] || { echo "bag not found: '$BAG'. Usage: ./play_bag.sh [RATE] [BAG]"; exit 1; }
ros2 bag play "$BAG" -r "${1:-0.3}" --read-ahead-queue-size 2000
