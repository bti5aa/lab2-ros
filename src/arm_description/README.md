# ROS 2 Robotic Arm — Starter Package

This starter contains Stage 1 of the assignment: the URDF model and an RViz2 display launch file.

## Model
- Base: 8 cm high
- L1: 12 cm vertical column
- L2: 15 cm arm segment
- L3: 9 cm forearm segment
- End effector body: 6 cm
- Four revolute joints: base yaw, shoulder pitch, elbow pitch, wrist pitch

The end-effector is currently a fixed body at the end of joint4. It is not a functioning two-finger gripper.

## Install on Ubuntu 24.04 / ROS 2 Jazzy
Copy `arm_description` into `~/ros2_ws/src/`, then run:

```bash
sudo apt update
sudo apt install -y ros-jazzy-robot-state-publisher ros-jazzy-joint-state-publisher-gui ros-jazzy-rviz2
cd ~/ros2_ws
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
source install/setup.bash
ros2 launch arm_description display.launch.py
```

Use the Joint State Publisher GUI sliders to move the four joints in RViz2.

## Important
This is a visualization model for Stage 1. Gazebo physics/control, JointTrajectory controller, and hardware bridge are later stages.
