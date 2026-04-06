import rclpy
from rclpy.node import Node
from nav_msgs.msg import OccupancyGrid
import json
import os

class MapToJson(Node):
    def __init__(self):
        super().__init__('map_to_json')

        self.subscription = self.create_subscription(
            OccupancyGrid,
            '/map',  # 🗺️ موضوع الخريطة
            self.listener_callback,
            10
        )

        self.get_logger().info("🟢 Subscribed to /map")
        self.map_count = 0  # لو عايز تحفظ أكتر من خريطة

    def listener_callback(self, msg):
        self.get_logger().info("📥 Received a map!")

        data = {
            'info': {
                'width': msg.info.width,
                'height': msg.info.height,
                'resolution': msg.info.resolution,
                'origin': {
                    'position': {
                        'x': msg.info.origin.position.x,
                        'y': msg.info.origin.position.y,
                    }
                }
            },
            'data': list(msg.data)  # 🧱 الخلايا: -1, 0, 100
        }

        file_path = os.path.join(os.getcwd(), 'map.json')
        with open(file_path, 'w') as f:
            json.dump(data, f)

        self.get_logger().info(f"✅ Map saved to: {file_path}")

def main(args=None):
    rclpy.init(args=args)
    node = MapToJson()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
