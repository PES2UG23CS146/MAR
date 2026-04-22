# Warehouse Maze-Solving Robot

Autonomous warehouse navigation robot built on ROS2 Humble and Gazebo. The robot receives a pickup zone command, navigates to the target zone via the shortest collision-free path, and returns to the home position autonomously.

## Demo

- Robot navigates a simulated warehouse structured as a maze with shelf rows and labeled pickup zones (A1, A2, B1, B2)
- Full Nav2 stack: A* global planning + DWB local planning + AMCL localization
- Single command to dispatch a mission: publish a zone name, robot handles the rest

## Stack

| Tool | Version |
|---|---|
| ROS2 | Humble |
| Gazebo | Classic 11 |
| Nav2 | Humble |
| slam_toolbox | Humble |
| OS | Ubuntu 22.04 / Lubuntu |

## Repository Structure
warehouse_ws/
└── src/
└── warehouse_robot/
├── urdf/         # Robot XACRO model
├── worlds/       # Gazebo warehouse world
├── launch/       # All launch files
├── config/       # Nav2, AMCL, SLAM, zones config
├── maps/         # Saved warehouse map
└── src/          # goal_sender.py node

## Setup

```bash
# Install dependencies
sudo apt update
sudo apt install -y ros-humble-navigation2 ros-humble-nav2-bringup \
  ros-humble-slam-toolbox ros-humble-gazebo-ros-pkgs \
  ros-humble-robot-state-publisher ros-humble-xacro

# Clone and build
git clone <YOUR_REPO_URL> ~/warehouse_ws
cd ~/warehouse_ws
colcon build --packages-select warehouse_robot
source install/setup.bash
```

## Usage

### Step 1 — Generate the map (run once)

```bash
ros2 launch warehouse_robot slam.launch.py
# Teleoperate the robot through the warehouse
ros2 run teleop_twist_keyboard teleop_twist_keyboard
# Save the map
cd ~/warehouse_ws/src/warehouse_robot/maps
ros2 run nav2_map_server map_saver_cli -f warehouse_map
```

### Step 2 — Run the full demo

```bash
ros2 launch warehouse_robot warehouse_demo.launch.py
```

### Step 3 — Send a zone command

```bash
# Available zones: A1  A2  B1  B2
ros2 topic pub --once /go_to_zone std_msgs/msg/String 'data: A1'
```

Robot navigates to the zone and returns home automatically.

## Nodes

| Node | Description |
|---|---|
| `goal_sender` | Subscribes to `/go_to_zone`, dispatches NavigateToPose goals, returns robot home after each mission |
| `amcl` | Localizes robot within saved map using particle filter |
| `bt_navigator` | Orchestrates the Nav2 navigation pipeline |
| `slam_toolbox` | Builds occupancy grid map during Phase 3 |

## Authors

- PES2UG23CS145 — Robot Model (URDF/XACRO)
- PES2UG23CS177 — Warehouse World (Gazebo)
- PES2UG23CS146 — SLAM and Localization
- PES2UG24CS817 — Navigation and Goal Sender