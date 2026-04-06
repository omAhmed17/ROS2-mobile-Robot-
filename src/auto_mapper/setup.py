from setuptools import setup
import os
from glob import glob

package_name = 'auto_mapper'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='omar',
    maintainer_email='omar@example.com',
    description='Room navigation module',
    license='Apache License 2.0',
    entry_points={
        'console_scripts': [
            'room_selector = auto_mapper.room_selector:main',
        ],
    },
)
