from setuptools import setup

setup(
    name='terracore', version='0.3.0', packages=['terracore'],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/terracore']),
        ('share/terracore', ['package.xml']),
        ('share/terracore/launch', ['launch/rover.launch.py']),
    ],
    install_requires=['setuptools'], zip_safe=False,
    maintainer='Harrison Labrecque',
    maintainer_email='HarrisonLabrecque@users.noreply.github.com',
    description='TerraCore four-wheel drive and ultrasonic telemetry for ROS 2 Humble',
    license='Unspecified',
    entry_points={'console_scripts': ['rover = terracore.node:main']},
)
