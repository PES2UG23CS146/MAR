import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import Command
def generate_launch_description():
	pkg = get_package_share_directory('warehouse_robot')
	urdf = os.path.join(pkg, 'urdf', 'warehouse_robot.urdf.xacro')
	return LaunchDescription([
		Node(
			package='robot_state_publisher',
			executable='robot_state_publisher',
			parameters=[{'robot_description': Command(['xacro ', urdf])}]
		),
		Node(
			package='joint_state_publisher_gui',
			executable='joint_state_publisher_gui',
		),
		Node(
			package='rviz2',
			executable='rviz2',
		),
	])
