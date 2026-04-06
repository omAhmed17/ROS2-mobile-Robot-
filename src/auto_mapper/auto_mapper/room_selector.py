import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
import yaml
import os
import time

class RoomSelector(Node):
    def __init__(self):
        super().__init__('room_selector')
        self.declare_parameter("room", "room_1")
        self.declare_parameter("room_file", "/home/omar/ros2_ws/src/articubot_one/maps/room_centers.yaml")

        self.navigator = BasicNavigator()
        self.timer = self.create_timer(2.0, self.send_goal)

    def send_goal(self):
        room = self.get_parameter("room").get_parameter_value().string_value
        path = self.get_parameter("room_file").get_parameter_value().string_value

        if not os.path.exists(path):
            self.get_logger().error(f"Room file not found: {path}")
            return

        with open(path, 'r') as f:
            data = yaml.safe_load(f)

        if room not in data['rooms']:
            self.get_logger().error(f"Room '{room}' not found in file.")
            return

        center = data['rooms'][room]['center']
        self.get_logger().info(f"🚀 Sending robot to {room} at {center}")

        goal = PoseStamped()
        goal.header.frame_id = 'map'
        goal.header.stamp = self.get_clock().now().to_msg()
        goal.pose.position.x = center[0]
        goal.pose.position.y = center[1]
        goal.pose.orientation.w = 1.0

        # 1. Send goal
        self.navigator.goToPose(goal)
        self.get_logger().info("🕒 Waiting for robot to reach goal...")

        # 2. Poll for completion
        while not self.navigator.isTaskComplete():
            time.sleep(0.1)

        # 3. Check result
        result_enum = self.navigator.getResult()
        success = (result_enum == TaskResult.SUCCEEDED)
        self.get_logger().info(f"✅ Goal result: {success}")

        if success:
            self.get_logger().info("🧼 Launching smart cleaner...")
            os.system("ros2 run smart_cleaner smart_cleaner")
        else:
            self.get_logger().warn("⚠️ Goal failed. Skipping cleaning.")

        self.timer.cancel()

def main(args=None):
    rclpy.init(args=args)
    node = RoomSelector()
    rclpy.spin(node)
    rclpy.shutdown()
