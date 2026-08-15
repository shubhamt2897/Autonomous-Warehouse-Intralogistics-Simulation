"""Launch the static CYNLR warehouse world in Gazebo (gz-sim 8 / Harmonic).

Static scene only: no robots, no controllers, no ROS 2 nodes beyond the
gz sim process itself. Sets GZ_SIM_RESOURCE_PATH so the world's <include>
model:// URIs resolve against warehouse_description/models, then starts
gz sim on worlds/warehouse.world.
"""
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    warehouse_gz_share = FindPackageShare('warehouse_gz')
    warehouse_description_share = FindPackageShare('warehouse_description')

    world_path = PathJoinSubstitution([warehouse_gz_share, 'worlds', 'warehouse.world'])
    models_path = PathJoinSubstitution([warehouse_description_share, 'models'])

    set_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=models_path,
    )

    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([FindPackageShare('ros_gz_sim'), 'launch', 'gz_sim.launch.py'])
        ),
        launch_arguments={'gz_args': [world_path, ' -r']}.items(),
    )

    return LaunchDescription([
        set_resource_path,
        gz_sim,
    ])
