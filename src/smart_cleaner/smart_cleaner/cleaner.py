import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose
import torch
import cv2
import os
import time
import threading
from sensor_msgs.msg import Image as RosImage
from cv_bridge import CvBridge
from google.cloud import vision
from google.cloud.vision_v1.types import Image as GVImage
import requests

class SmartCleaner(Node):
    def __init__(self):
        super().__init__('smart_cleaner')

        # === Nav2 ===
        self.nav_to_pose_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')

        # === YOLOv5 ===
        self.model = torch.hub.load('ultralytics/yolov5', 'yolov5n', pretrained=True)
        self.model.conf = 0.5

        # === Google Vision ===
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "/home/omar/.secrets/google_key.json"
        self.vision_client = vision.ImageAnnotatorClient()
        self.latest_google_labels = []
        self.last_google_update_time = 0

        # === Camera ===
        self.bridge = CvBridge()
        self.latest_frame = None
        self.create_subscription(RosImage, '/camera/image_raw', self.image_callback, 10)

        # === Label Filters ===
        self.clean_labels = ['dust', 'trash', 'dirt', 'paper', 'debris', 'waste']
        self.forbidden_labels = ['person', 'wire', 'foot', 'eye', 'face']

        # === Room & Path ===
        self.cleaning_path = [
            (2.0, 1.0), (2.0, 2.0), (2.0, 3.0),
            (3.0, 3.0), (3.0, 2.0), (3.0, 1.0),
            (4.0, 1.0), (4.0, 2.0), (4.0, 3.0)
        ]
        self.base_position = (1.0, 1.0)

        self.google_thread = threading.Thread(target=self.run_google_vision_loop, daemon=True)
        self.google_thread.start()

        self.get_logger().info("🚀 Smart Cleaner initialized. Waiting to start.")
        self.timer = self.create_timer(3.0, self.start_cleaning_pattern)
        self.path_index = 0
        self.in_cleaning_mode = False

    def image_callback(self, msg):
        try:
            self.latest_frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().warning(f"CVBridge error: {e}")

    def run_google_vision_loop(self):
        while True:
            if self.latest_frame is not None:
                try:
                    resized = cv2.resize(self.latest_frame, (320, 240))
                    _, buffer = cv2.imencode(".jpg", resized)
                    image = GVImage(content=buffer.tobytes())
                    response = self.vision_client.label_detection(image=image)
                    labels = [label.description.lower() for label in response.label_annotations]
                    self.latest_google_labels = labels
                    self.last_google_update_time = time.time()
                except Exception as e:
                    self.get_logger().warning(f"Google Vision error: {e}")
            time.sleep(1)

    def detect_trash(self):
        if self.latest_frame is None:
            return []
        try:
            results = self.model(self.latest_frame)
            labels = [self.model.names[int(cls)] for *_, _, cls in results.xyxy[0]]
            all_labels = labels + self.latest_google_labels if time.time() - self.last_google_update_time < 5 else labels
            return [label for label in all_labels if label in self.clean_labels]
        except Exception as e:
            self.get_logger().warning(f"YOLO error: {e}")
            return []

    def send_goal(self, x, y, callback=None):
        goal_msg = NavigateToPose.Goal()
        goal_msg.pose.header.frame_id = "map"
        goal_msg.pose.header.stamp = self.get_clock().now().to_msg()
        goal_msg.pose.pose.position.x = x
        goal_msg.pose.pose.position.y = y
        goal_msg.pose.pose.orientation.w = 1.0
        
        self.nav_to_pose_client.wait_for_server()
        future = self.nav_to_pose_client.send_goal_async(goal_msg)
        if callback:
            future.add_done_callback(callback)
        return future

    def start_cleaning_pattern(self):
        if self.in_cleaning_mode:
            return

        self.in_cleaning_mode = True
        self.get_logger().info("🧹 Starting zigzag room cleaning")

        def next_step(_):
            time.sleep(2)
            trash_found = self.detect_trash()
            if trash_found:
                self.get_logger().info(f"🗑️ Detected trash: {trash_found}. Simulating cleaning...")
                time.sleep(3)
            self.path_index += 1
            if self.path_index < len(self.cleaning_path):
                x, y = self.cleaning_path[self.path_index]
                self.send_goal(x, y, next_step)
            else:
                self.get_logger().info("✅ Room cleaned. Returning to base.")
                bx, by = self.base_position
                self.send_goal(bx, by, self.on_returned_home)

        x, y = self.cleaning_path[self.path_index]
        self.send_goal(x, y, next_step)

    def on_returned_home(self, _):
        self.get_logger().info("🏠 Returned to base. Cleaning complete.")
        self.in_cleaning_mode = False


def main(args=None):
    rclpy.init(args=args)
    node = SmartCleaner()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("🛑 Shutting down...")
    finally:
        node.destroy_node()
        rclpy.shutdown()
