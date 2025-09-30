from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import Command, PathJoinSubstitution, FindExecutable
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    pkg_name = 'caster_package'
    
    # Get package share directory
    pkg_share = FindPackageShare(package=pkg_name)
    
    # Define file paths
    urdf_file = PathJoinSubstitution([pkg_share, 'urdf', 'caster.urdf.xacro'])
    rviz_config_file = PathJoinSubstitution([pkg_share, 'config', 'caster.rviz'])

    # Generate robot description from xacro
    robot_description_content = Command([
        FindExecutable(name='xacro'),
        ' ',
        urdf_file
    ])

    return LaunchDescription([
        # Joint State Publisher GUI for controlling joints
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            name='joint_state_publisher_gui',
            output='screen'
        ),
        
        # Robot State Publisher
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            parameters=[{
                'robot_description': robot_description_content,
                'use_sim_time': False
            }],
            output='screen'
        ),
        
        # RViz2 for visualization
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_config_file],
            output='screen'
        ),
    ])