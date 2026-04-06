from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='smart_cleaner',
            executable='smart_cleaner',
            name='smart_cleaner',
            output='screen'
        )
    ])
