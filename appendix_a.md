## Appendix A: Handheld camera experiment

This part was done in a pair. Our code, configuration, estimated trajectory and plots are in a shared repository: [Efrata-Habte/Openvins-handheld](https://github.com/Efrata-Habte/Openvins-handheld). Video of the run: [screen recording on Google Drive](https://drive.google.com/file/d/1HAmiPPO2pjKbm1Ks4cLUFpmszMLgOftP/view?usp=sharing).

**Setup.** We recorded a walk along the first-floor corridor of the NB building with an iPhone 11 and the Spectacular Rec app, which saves the video together with the phone's IMU data. We marked the starting point with an X on a sheet of paper on the floor, walked the loop, and came back to the X. The first and last video frames both show it. A separate [video](https://drive.google.com/file/d/1n5YTse5xxdKpUuo3yK_t_lhdzXddK8jO/view) shows Zeamanuel recording the walk. The recording lasts 85 s, with 1920x1440 images at 30 Hz and IMU data at 100 Hz. We converted it to a ROS 2 bag, keeping every second image (15 Hz) and shrinking it to 640x480. OpenVINS ran with one camera and the phone's IMU on the computer and OpenVINS version described in Section 4. Table A1 lists every parameter changed from the `euroc_mav` configuration.

| Parameter | Default | Used | Reason |
|---|---|---|---|
| `use_stereo`, `max_cameras` | true, 2 | false, 1 | The recording has one camera |
| Camera intrinsics and extrinsics | EuRoC | From the app | Different camera |
| `init_dyn_use` | false | true | The phone was already moving at the start |
| `init_imu_thresh` | 1.5 | 0.5 | Less motion needed to start |
| `init_dyn_mle_max_time` | 0.05 s | 1.0 s | Start-up was unreliable (see problems) |
| Accelerometer noise, random walk | 0.002, 0.003 | 0.00732, 0.00067 | Consumer-grade IMU |
| Gyroscope noise, random walk | 0.00017, 0.0000194 | 0.000542, 0.0000117 | Consumer-grade IMU |

Table A1. Changed parameters. The IMU noise values come from the RealSense T265 configuration included with OpenVINS. We did not measure them on the phone.

**Calibration.** We filmed a chessboard with 9x6 inner corners on a laptop screen, using the same phone and app, and calibrated the camera with OpenCV (`calibrate.py`). The app also stores the intrinsic parameters reported by the phone.

| Parameters at 640x480 | fx (px) | fy (px) | cx (px) | cy (px) | Distortion k1, k2, p1, p2 |
|---|---|---|---|---|---|
| Our chessboard calibration | 548.6 | 548.8 | 322.8 | 240.9 | 0.310, -1.527, 0.002, 0.002 |
| Phone app, used in the run | 497.2 | 497.2 | 320.3 | 238.1 | 0, 0, 0, 0 |

Table A2. Camera intrinsic parameters. The reprojection error of the chessboard calibration was 0.27 px at full resolution.

The two focal lengths differ by about 10%. The low reprojection error does not prove that our value is right: with the focal length fixed to the app's value, the same images still fit to 0.34 px. The board was tilted by only about 12 degrees on average and stayed near the middle of the image, and under those conditions focal length, distance and distortion are hard to separate. In four short test runs with the chessboard values, one lost tracking. We therefore used the app's values as the starting point, and OpenVINS was set to refine them while running.

**Result.** The estimated path is 62.1 m long and has the shape of a closed loop. The distance between its first and last pose is **1.26 m, or 2.0% of the path**. Almost all of it is horizontal (1.25 m), and the height differs by only 0.08 m.

![Handheld run in RViz](handheld/plots/rviz_loop.png)

Figure A1. The handheld run in RViz at the end of the loop. The green line is the estimated path and the grid squares are 1 m. The camera image at the lower left shows the X at the starting point.

![Estimated handheld trajectory from above](handheld/plots/loop_trajectories.png)

Figure A2. The estimated path from above. It starts at (0, 0), and the gap to the other end is the end-point error.

This number has two weaknesses. First, OpenVINS needed 2.4 s to initialize, and the phone was already moving by then, so its first pose is a short distance away from the X. The 1.26 m includes that distance as well as the drift. Second, the result changes between runs, because the moment of initialization depends on the load of the computer. Eight full runs with the same settings gave end-point errors from 1.2 m to 2.5 m, or about 2% to 4%.

**What worked.** With the final settings the filter initialized while the phone was moving and tracked the whole walk. It gave a plausible path length even though one camera cannot measure scale, because the accelerometer provides it. The height stayed almost constant because gravity gives the filter a fixed vertical direction, so roll and pitch do not drift freely.

**What failed.** The loop does not close. Position and heading have no absolute reference in visual-inertial odometry, so small errors add up along the path (Section 2). A small heading error is enough to move the end of a long walk sideways. OpenVINS did not recognize the X when we returned, because it is odometry without loop closure. These conditions probably made the drift worse, although we did not test them one by one:

- The walkway was tight, so walls and furniture were close to the camera and left the image quickly, and we had to turn sharply. The phone turned at up to about 80 degrees per second, mostly at the far end of the loop.
- The phone jerked a little while we walked, which blurs images and makes features harder to track.
- The floor is shiny, with plain tiles and reflections. It offers few good corners, and reflections move differently from the floor.
- The distance between the camera and the IMU was set to zero, as the app reports it. The real distance is small but not zero.

**Problems and solutions.**

| Problem | Diagnosis | Solution |
|---|---|---|
| OpenVINS never started and gave no poses | The log said "platform moving too much". The default initialization needs the phone to stand still first, which did not happen in our recording | Turned on dynamic initialization (`init_dyn_use`) |
| In some runs the path shot off in a nearly straight line, up to kilometres away | Repeating the same run showed that 3 of 18 failed, always just after start-up. The starting moment changed between runs, and the solver sometimes hit its 0.05 s limit | Raised the limit to 1 s and used consumer-grade IMU noise. None of the next 22 runs failed |
| `rec_to_bag.py` crashed on ROS 2 Jazzy | It was written for Humble, and Jazzy's bag library needs an extra topic number | The script now detects which version it runs on |
| A stopped OpenVINS kept running into the next run | The process ignored the normal stop signal | The run scripts now force it to stop |
| Chessboard focal length 10% above the app's | Little tilt, and the board only near the image centre | Not solved. We used the app's values and report both |

Because the starting moment still varies, the start-up problem is reduced but may not be completely removed. If we repeated this, we would stand still over the X for a few seconds at the start and end, hold the phone more steadily, tilt the chessboard more, and measure the phone's IMU noise.
