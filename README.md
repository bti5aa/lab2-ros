Robotic Arm --- ROS 2 Jazzy
A four-degree-of-freedom robotic arm project built with ROS 2 Jazzy,
URDF, Gazebo (gz sim), ros2_control, RViz2, and a
Python/Tkinter control interface.
> \*\*Project status:\*\* The software simulation and basic joint-motion
> workflow have been implemented and tested. A unified Gazebo--RViz2
> launch, quantitative Cartesian-path validation, and physical
> servo/microcontroller control are still pending.
1. Project Overview
The project models a serial robotic arm with four revolute joints. The
robot is described using URDF, loaded into Gazebo, and controlled
through a ROS 2 joint trajectory controller.
A desktop GUI provides: - Four joint sliders. - Forward-kinematics
position display. - Cartesian X, Y, and Z target inputs. -
Move-to-position and linear-waypoint commands. - A reset command for the
joint positions.
2. Robot Dimensions
Component                Dimension
---
Base                          8 cm
Link 1 (L1)                  12 cm
Link 2 (L2)                  15 cm
Link 3 (L3)                   9 cm
End-effector section          6 cm
Kinematic chain:
``` text
base\_link
  └── joint1 (revolute)
       └── L1
            └── joint2 (revolute)
                 └── L2
                      └── joint3 (revolute)
                           └── L3
                                └── joint4 (revolute)
                                     └── end\_effector
```
The end-effector geometry is currently a model component; an
independently actuated gripper has not been implemented.
3. Repository Structure
``` text
lab2-ros/
├── src/
│   ├── arm\_description/
│   │   ├── urdf/
│   │   ├── rviz/
│   │   └── launch/
│   ├── arm\_simulation/
│   │   ├── config/
│   │   ├── worlds/
│   │   └── launch/
│   ├── arm\_controller/
│   │   └── ...
│   └── arm\_gui/
│       └── ...
└── README.md
```
The exact internal file layout may vary as the packages evolve.
4. Requirements
Ubuntu 24.04
ROS 2 Jazzy
Gazebo compatible with the installed ROS 2 Jazzy integration
`colcon`
Python 3
Tkinter (for the desktop GUI)
ROS 2 packages and dependencies declared by the project manifests
This project was developed in Ubuntu 24.04 running under WSL 2. GUI
applications require a working graphical environment.
5. Build the Workspace
Open a terminal in the repository root.
``` bash
source /opt/ros/jazzy/setup.bash
cd \~/robotic\_arm\_project
```
Install any missing dependencies declared by the package manifests:
``` bash
rosdep update
rosdep install --from-paths src --ignore-src -r -y
```
Build the packages:
``` bash
colcon build --symlink-install
```
Source the workspace:
``` bash
source install/setup.bash
```
For a new terminal, source both ROS 2 and the workspace again:
``` bash
source /opt/ros/jazzy/setup.bash
source \~/robotic\_arm\_project/install/setup.bash
```
If your repository is in a different directory, replace
`\~/robotic\_arm\_project` with its actual path.
6. Running the Project
6.1 Launch the Gazebo simulation
Use the simulation launch file provided by `arm\_simulation`. The launch
filename can be checked with:
``` bash
ros2 pkg prefix arm\_simulation
find \~/robotic\_arm\_project/src/arm\_simulation/launch -maxdepth 1 -type f
```
Then run the launch file using its actual registered name, for example:
``` bash
ros2 launch arm\_simulation spawn\_arm.launch.py
```
The simulation launch starts the Gazebo world, spawns the robot, and
brings up the configured controllers.
6.2 Check the controllers
In a second terminal, source the environments and check the controller
manager:
``` bash
source /opt/ros/jazzy/setup.bash
source \~/robotic\_arm\_project/install/setup.bash
ros2 control list\_controllers
```
The expected controllers are: - `joint\_state\_broadcaster` -
`arm\_controller`
Both should report `active` before sending trajectory commands.
6.3 Send a trajectory from the Python node
Run:
``` bash
ros2 run arm\_controller arm\_mover
```
The node publishes joint trajectory commands to:
``` text
/arm\_controller/joint\_trajectory
```
6.4 Run the GUI
The GUI is provided by the `arm\_gui` package. Inspect the package's
installed executables or setup configuration to confirm the executable
name:
``` bash
ros2 pkg executables arm\_gui
```
Run the executable listed for the GUI package:
``` bash
ros2 run arm\_gui <gui\_executable>
```
Replace `<gui\_executable>` with the name returned by the previous
command.
7. ROS 2 Interfaces
---
Interface                            Purpose
---
`/arm\_controller/joint\_trajectory`   Receives trajectory commands for
the arm controller.
Joint-state feedback                 Reports the simulated joint states.
`/clock`                             Simulation time bridged from Gazebo
to ROS 2.
8. Control and Kinematics
Forward kinematics
Forward kinematics calculates the end-effector pose from the four joint
values. The GUI uses this calculation to display the resulting Cartesian
position.
Inverse kinematics
Inverse kinematics calculates joint values for a requested Cartesian
target. A target may be unreachable or may have multiple possible
solutions, depending on the arm geometry and joint limits.
Linear movement
The GUI generates intermediate Cartesian waypoints and converts them
into joint targets. This is waypoint-based motion; exact straight-line
tracking has not yet been independently measured against the simulated
end-effector path.
9. Current Implementation Status
---
Feature                             Status
---
Four-joint URDF robot model         Implemented
Gazebo simulation                   Implemented and launched
`ros2\_control` configuration        Implemented
Joint-state broadcaster             Tested active
Joint trajectory controller         Tested active
Python trajectory publisher         Implemented and tested for
simulated motion
GUI joint controls                  Implemented and tested
Forward/inverse kinematics          Implemented
functions
Quantitative linear-path accuracy   Pending
test
Single launch synchronizing Gazebo  Pending
and RViz2
Physical servo and microcontroller  Not implemented
bridge
Servo firmware and wiring           Not implemented
documentation
10. Known Limitations and Next Steps
Unified simulation and visualization: Create one launch
description that starts Gazebo and RViz2 while ensuring RViz2
receives the joint-state feedback from Gazebo. Avoid running a
separate joint-state GUI as a competing state source.
Portable configuration paths: Replace hard-coded absolute paths
with package-share path resolution.
Trajectory validation: Record the end-effector position during a
linear command and calculate its deviation from the intended
Cartesian line.
Physical hardware: Add a ROS 2 bridge/subscriber,
microcontroller firmware, servo calibration, angle clamping, PWM
output, and a documented pin map.
Electrical safety: Use a suitable external servo power supply
and connect the microcontroller and servo supply grounds together.
Gripper: Add a separately controlled gripper joint if active
gripping is required.
11. Troubleshooting
Package or executable not found
Rebuild and source the workspace:
``` bash
cd \~/robotic\_arm\_project
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
source install/setup.bash
```
Controller manager is not available
Confirm Gazebo and the robot model started successfully.
Check the terminal output from the simulation launch.
Verify the `gz\_ros2\_control` plugin and controller configuration are
loaded.
Wait for controller startup, then run
`ros2 control list\_controllers`.
GUI does not open under WSL 2
Confirm that the WSL graphical environment is available and that Tkinter
is installed:
``` bash
sudo apt update
sudo apt install python3-tk
```
ROS 2 commands cannot find the packages
Source the ROS 2 distribution and the workspace in the same terminal:
``` bash
source /opt/ros/jazzy/setup.bash
source \~/robotic\_arm\_project/install/setup.bash
```
