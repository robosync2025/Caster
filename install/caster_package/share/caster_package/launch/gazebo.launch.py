from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import Command, PathJoinSubstitution, FindExecutable
from launch_ros.substitutions import FindPackageShare
from launch.actions import ExecuteProcess, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import os

def generate_launch_description():
    pkg_name = 'caster_package'
    pkg_share = FindPackageShare(package=pkg_name).find(pkg_name)
    
    # Define file paths
    urdf_file = PathJoinSubstitution([pkg_share, 'urdf', 'caster.urdf.xacro'])
    world_file = PathJoinSubstitution([pkg_share, 'worlds', 'empty.world'])
    
    # Generate robot description from xacro
    robot_description_content = Command([
        FindExecutable(name='xacro'),
        ' ',
        urdf_file
    ])

    return LaunchDescription([
        # Launch Gazebo
        ExecuteProcess(
            cmd=['gazebo', '--verbose', world_file, '-s', 'libgazebo_ros_init.so', '-s', 'libgazebo_ros_factory.so'],
            output='screen'
        ),
        
        # Publish robot description to parameter server
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{
                'robot_description': robot_description_content,
                'use_sim_time': True
            }]
        ),
        
        # Spawn robot in Gazebo
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            name='spawn_entity',
            output='screen',
            arguments=[
                '-entity', 'zeta_robot',
                '-topic', 'robot_description',
                '-x', '0.0',
                '-y', '0.0', 
                '-z', '0.1',
                '-Y', '0.0'
            ]
        ),
        
        # Joint State Publisher (optional - for manual joint control)
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher',
            output='screen',
            parameters=[{'use_sim_time': True}]
        ),
         
        Node(
            package='controller_manager',
            executable='spawner',
            arguments=['diff_drive_controller', '-c', '/controller_manager'],
            output='screen',
        ),

    ])