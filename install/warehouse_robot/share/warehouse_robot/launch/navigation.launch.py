import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.substitutions import Command

def generate_launch_description():
    pkg = get_package_share_directory('warehouse_robot')
    urdf = os.path.join(pkg, 'urdf', 'warehouse_robot.urdf.xacro')
    world = os.path.join(pkg, 'worlds', 'warehouse.world')
    map_file = os.path.join(pkg, 'maps', 'warehouse_map.yaml')
    nav2_params = os.path.join(pkg, 'config', 'nav2_params.yaml')
    amcl_config = os.path.join(pkg, 'config', 'amcl.yaml')
    rviz_config = os.path.join(pkg, 'rviz', 'robot_view.rviz')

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
        parameters=[{
            'robot_description': Command(['xacro ', urdf]),
            'use_sim_time': True
        }]
    )

    spawn = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-topic', 'robot_description',
            '-entity', 'warehouse_robot',
            '-x', '-3.0', '-y', '5.0', '-z', '0.01'
        ],
    )

    map_server = Node(
        package='nav2_map_server',
        executable='map_server',
        parameters=[{
            'use_sim_time': True,
            'yaml_filename': map_file
        }]
    )

    amcl = Node(
        package='nav2_amcl',
        executable='amcl',
        parameters=[
            amcl_config,
            {'use_sim_time': True}
        ]
    )

    nav2 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(
                get_package_share_directory('nav2_bringup'),
                'launch',
                'navigation_launch.py'
            )
        ]),
        launch_arguments={
            'use_sim_time': 'True',
            'params_file': nav2_params,
        }.items()
    )

    lifecycle_manager_loc = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_localization',
        parameters=[{
            'use_sim_time': True,
            'autostart': True,
            'node_names': ['map_server', 'amcl']
        }]
    )

    goal_sender = Node(
        package='warehouse_robot',
        executable='goal_sender.py',
        output='screen'
    )

    rviz = TimerAction(
        period=5.0,
        actions=[Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', rviz_config],
            parameters=[{'use_sim_time': True}]
        )]
    )

    return LaunchDescription([
        gazebo,
        robot_state_pub,
        spawn,
        map_server,
        amcl,
        lifecycle_manager_loc,
        nav2,
        goal_sender,
        rviz
    ])
