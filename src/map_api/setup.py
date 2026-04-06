from setuptools import setup

package_name = 'map_api'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='omar',
    maintainer_email='omar@example.com',
    description='Convert /map topic to JSON',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'map_to_json = map_api.map_to_json:main',
        ],
    },
)
