from setuptools import setup
import os
from glob import glob

package_name = 'smart_cleaner'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        # Register the package with ROS 2
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),

        # Include the package.xml file
        ('share/' + package_name, ['package.xml']),

        # Install the launch files
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='omar',
    maintainer_email='omar@example.com',
    description='Smart cleaner robot using YOLO and Google Vision.',
    license='Apache License 2.0',
    entry_points={
        'console_scripts': [
            'smart_cleaner = smart_cleaner.cleaner:main',
        ],
    },
)
