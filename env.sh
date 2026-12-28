#!/bin/bash
# Shared settings, sourced by the run scripts. Override any of these when needed:
#   ROS_SETUP  ROS 2 setup.bash    OV_WS  OpenVINS workspace
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ -z "$ROS_SETUP" ]; then
  for d in "$ROS_DISTRO" jazzy humble; do
    [ -n "$d" ] && [ -f "/opt/ros/$d/setup.bash" ] && ROS_SETUP="/opt/ros/$d/setup.bash" && break
  done
fi
[ -f "$ROS_SETUP" ] || { echo "ROS 2 not found: set ROS_SETUP"; exit 1; }
source "$ROS_SETUP"

if [ -z "$OV_WS" ]; then
  for d in "$HOME/ov_ws" /root/ws_ov; do
    [ -f "$d/install/setup.bash" ] && OV_WS="$d" && break
  done
fi

load_openvins() {
  [ -f "$OV_WS/install/setup.bash" ] || { echo "OpenVINS not found: set OV_WS"; exit 1; }
  source "$OV_WS/install/setup.bash"
}

# OpenVINS can ignore a normal stop, so force it if it is still there after 2 s
stop_old_runs() {
  pkill -f run_subscribe_msckf; pkill -x rviz2; pkill -f "ros2 bag play"
  sleep 2
  pkill -9 -f run_subscribe_msckf; pkill -9 -x rviz2
}

# use the existing screen; start a virtual desktop (noVNC, port 6080) only if there is none
start_display() {
  export LIBGL_ALWAYS_SOFTWARE=1
  [ -n "$DISPLAY" ] && [ "$DISPLAY" != ":1" ] && return
  export DISPLAY=:1
  if ! pgrep -x Xvfb >/dev/null; then
    rm -f /tmp/.X1-lock
    setsid Xvfb :1 -screen 0 1280x720x24 >/tmp/xvfb.log 2>&1 &
    sleep 2
  fi
  pgrep -x fluxbox >/dev/null || setsid fluxbox >/tmp/fluxbox.log 2>&1 &
  pgrep -x x11vnc >/dev/null || setsid x11vnc -display :1 -forever -shared -nopw -localhost -rfbport 5900 >/tmp/x11vnc.log 2>&1 &
  pgrep -f websockify >/dev/null || setsid websockify --web=/usr/share/novnc 6080 localhost:5900 >/tmp/novnc.log 2>&1 &
}
