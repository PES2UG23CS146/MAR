#!/usr/bin/env python3
"""
Receives a zone name (string) on topic /go_to_zone,
sends the robot to that zone via Nav2 NavigateToPose,
then returns the robot to 'home'.
"""

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import String
import math
import yaml
import os
from ament_index_python.packages import get_package_share_directory


def yaw_to_quaternion(yaw):
    return (0.0, 0.0, math.sin(yaw / 2.0), math.cos(yaw / 2.0))


class GoalSender(Node):

    def __init__(self):
        super().__init__('goal_sender')

        # Load zones
        pkg = get_package_share_directory('warehouse_robot')
        zones_file = os.path.join(pkg, 'config', 'zones.yaml')

        with open(zones_file, 'r') as f:
            data = yaml.safe_load(f)

        self.zones = data['zones']
        self.get_logger().info(f'Loaded zones: {list(self.zones.keys())}')

        self._action_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        self._busy = False
        self._current_target = None

        self.sub = self.create_subscription(
            String,
            '/go_to_zone',
            self.zone_callback,
            10
        )

        self.get_logger().info('GoalSender ready. Publish zone name to /go_to_zone')

    def zone_callback(self, msg):
        zone = msg.data.strip()

        if self._busy:
            self.get_logger().warn(f'Robot is busy. Ignoring request: {zone}')
            return

        if zone not in self.zones:
            self.get_logger().error(
                f'Unknown zone: {zone}. Available: {list(self.zones.keys())}'
            )
            return

        self.get_logger().info(f'--- Mission: HOME -> {zone} -> HOME ---')
        self._busy = True
        self._current_target = zone

        self.send_goal(zone, on_done=self.return_home)

    def make_pose(self, zone_name):
        z = self.zones[zone_name]

        pose = PoseStamped()
        pose.header.frame_id = 'map'
        pose.header.stamp = self.get_clock().now().to_msg()

        pose.pose.position.x = float(z['x'])
        pose.pose.position.y = float(z['y'])
        pose.pose.position.z = 0.0

        qx, qy, qz, qw = yaw_to_quaternion(float(z.get('yaw', 0.0)))

        pose.pose.orientation.x = qx
        pose.pose.orientation.y = qy
        pose.pose.orientation.z = qz
        pose.pose.orientation.w = qw

        return pose

    def send_goal(self, zone_name, on_done=None):
        self.get_logger().info(f'Navigating to zone: {zone_name}')

        goal_msg = NavigateToPose.Goal()
        goal_msg.pose = self.make_pose(zone_name)

        self._action_client.wait_for_server()

        future = self._action_client.send_goal_async(goal_msg)
        future.add_done_callback(lambda f: self.goal_accepted(f, on_done))

    def goal_accepted(self, future, on_done):
        handle = future.result()

        if not handle.accepted:
            self.get_logger().error('Goal rejected by Nav2')
            self._busy = False
            return

        result_future = handle.get_result_async()
        result_future.add_done_callback(lambda f: self.goal_done(f, on_done))

    def goal_done(self, future, on_done):
        result = future.result()
        self.get_logger().info(f'Reached {self._current_target}!')

        if on_done:
            on_done()
        else:
            self._busy = False

    def return_home(self):
        self.get_logger().info('Returning to home...')
        self._current_target = 'home'
        self.send_goal('home', on_done=self.mission_complete)

    def mission_complete(self):
        self.get_logger().info('Mission complete. Back at home.')
        self._busy = False


def main(args=None):
    rclpy.init(args=args)
    node = GoalSender()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

