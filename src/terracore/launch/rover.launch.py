from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    defaults = {
        'hardware': (False, bool), 'device_id': (0, int),
        'speed': (0.4, float), 'threshold_m': (0.20, float),
        'phase_s': (10.0, float), 'runtime_s': (600.0, float),
        'sim_left_m': (0.8, float), 'sim_right_m': (0.8, float),
    }
    args = [DeclareLaunchArgument(k, default_value=str(v).lower())
            for k, (v, _) in defaults.items()]
    params = {k: ParameterValue(LaunchConfiguration(k), value_type=t)
              for k, (_, t) in defaults.items()}
    return LaunchDescription(args + [
        Node(package='terracore', executable='rover', namespace='terracore',
             parameters=[params], output='screen')
    ])
