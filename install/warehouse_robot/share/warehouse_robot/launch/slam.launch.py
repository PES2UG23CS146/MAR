import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.substitutions import Command


def generate_launch_description():
    pkg = get_package_share_directory('warehouse_robot')

    urdf = os.path.join(pkg, 'urdf', 'warehouse_robot.urdf.xacro')
    world = os.path.join(pkg, 'worlds', 'warehouse.world')
    slam_config = os.path.join(pkg, 'config', 'slam_toolbox.yaml')

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(
                get_package_share_directory('gazebo_ros'),
                'launch',
                'gazebo.launch.py'
            )
        ]),
        launch_arguments={'world': world}.items()
    )

    robot_state_pub = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[
            {
                'robot_description': Command(['xacro ', urdf]),
                'use_sim_time': True
            }
        ]
    )

    spawn = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-topic', 'robot_description',
            '-entity', 'warehouse_robot',
            '-x', '-3.0',
            '-y', '5.0',
            '-z', '0.01'
        ],
    )

    slam = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        parameters=[slam_config, {'use_sim_time': True}],
        output='screen'
    )

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=[
            '-d',
            os.path.join(pkg, 'config', 'slam.rviz')
        ],
    )

    return LaunchDescription([
        gazebo,
        robot_state_pub,
        spawn,
        slam,
        rviz
    ])
