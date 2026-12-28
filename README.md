# OpenVINS on a handheld phone recording

A closed-loop walk recorded with an iPhone 11, run through [OpenVINS](https://github.com/rpng/open_vins) in ROS 2 with one camera and the phone's IMU. This is Part 5 of the assignment *Odometry from Papers to Real Data*, by Efrata Melese and Zeamanuel Mebit.

**Result:** 62.1 m path, 1.26 m end-point error (2.0%). Eight full runs gave 1.2 to 2.5 m.
**Video:** [RViz screen recording](https://drive.google.com/file/d/1HAmiPPO2pjKbm1Ks4cLUFpmszMLgOftP/view?usp=sharing)
**Write-up:** [appendix_a.md](appendix_a.md)

![Trajectory in RViz](handheld/plots/rviz_loop.png)

## Requirements

- Ubuntu 24.04 with ROS 2 Jazzy (tested, in WSL 2). The scripts also support Humble, but the current version is untested there.
- OpenVINS commit `69488123ed`, built in `~/ov_ws`. On Jazzy it needs the two patches in [openvins-replication-final/patches](https://github.com/Efrata-Habte/openvins-replication-final/tree/main/patches).
- Python 3 with OpenCV and NumPy, and [evo](https://github.com/MichaelGrupp/evo) for the plots.

If ROS 2 or OpenVINS is somewhere else, set `ROS_SETUP` (path to `setup.bash`) or `OV_WS` (OpenVINS workspace).

## Data

The raw recording is too large for GitHub. Put the unzipped Spectacular Rec folder in `data/`, so that it contains `data.mov`, `data.jsonl` and `calibration.json`.

## Run

Prepare once:

```bash
source /opt/ros/jazzy/setup.bash
python3 handheld_setup.py data          # writes handheld/config
python3 rec_to_bag.py data data/bag     # 1275 images, 8507 IMU messages
```

Then use three terminals:

```bash
# 1: OpenVINS and RViz
./run_handheld.sh

# 2: saves the path; Ctrl+C at the end prints the end-point error
source /opt/ros/jazzy/setup.bash
python3 log_pose.py

# 3: once RViz is open
./play_bag.sh 1.0 data/bag
```

Zoom out in RViz to see the whole loop. `log_pose.py` overwrites `handheld/trajectory_tum.txt`.

Plots:

```bash
evo_traj tum handheld/trajectory_tum.txt --plot_mode xy --save_plot handheld/plots/loop.png
```

Camera calibration from a video of a chessboard with 9x6 inner corners:

```bash
python3 calibrate.py "calibration video/data.mov" 60
```

## Files

| Path | Content |
|---|---|
| `handheld/config/` | OpenVINS configuration for the phone |
| `handheld/trajectory_tum.txt` | Estimated trajectory of the final run |
| `handheld/calibration_result.txt` | Chessboard calibration output |
| `handheld/plots/` | RViz screenshot and trajectory plots |
| `env.sh` | Shared settings for the run scripts |
| `run_openvins.sh`, `results/` | Earlier benchmark run on EuRoC V1_01_easy |

## If something goes wrong

- **The path shoots off in a straight line:** start-up failed. Stop all three terminals and run again.
- **No path appears:** OpenVINS needs a few seconds to initialize. If it never does, check that `init_dyn_use` is `true` in `handheld/config/estimator_config.yaml`.
