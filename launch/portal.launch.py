import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
from launch.conditions import IfCondition


def generate_launch_description():
    pkg_share = get_package_share_directory("ros2_web_gui_portal")

    default_config_file = os.path.join(pkg_share, "config", "gui_topics.yaml")

    namespace_arg = DeclareLaunchArgument(
        "web_gui_namespace",
        default_value="",
        description="Namespace for the nodes"
    )

    browser_name_arg = DeclareLaunchArgument(
        "browser_name",
        default_value="ROS 2 Web GUI",
        description="Name of the browser window"
    )

    url_links_config_arg = DeclareLaunchArgument(
        "url_links_config",
        default_value=default_config_file,
        description="Custom URL links config file"
    )

    port_arg = DeclareLaunchArgument(
        "port",
        default_value="9000",
        description="port number for network."
    )

    wait_for_subscribers_arg = DeclareLaunchArgument(
        "wait_for_subscribers",
        default_value="False",
        description="Wait for subscribers to be set up before starting the FastAPI server"
    )

    ui_bringup_arg = DeclareLaunchArgument(
        "ui_bringup",
        default_value="True",
        description="turn on the default engine for UI window (Blockly site)"
    )

    qrcode_view_arg = DeclareLaunchArgument(
        "qrcode_view",
        default_value="True",
        description="turn on the RQT Image View for QRcode.",
    )

    ros2_manager_node = Node(
        package="ros2_web_gui_portal",
        executable="portal_node",
        name="ros2_web_gui_node",
        namespace=LaunchConfiguration('web_gui_namespace'),
        output="screen",
        parameters=[
            {
                "browser_name": LaunchConfiguration("browser_name"),
                "web_portal_config_file": LaunchConfiguration("url_links_config"),
                "web_portal_port": LaunchConfiguration("port"),
                "wait_for_subscribers": LaunchConfiguration("wait_for_subscribers"),
                "ui_bringup": LaunchConfiguration("ui_bringup"),
            }
        ]
    )


    return LaunchDescription([
        namespace_arg,
        browser_name_arg,
        url_links_config_arg,
        port_arg,
        wait_for_subscribers_arg,
        ui_bringup_arg,
        qrcode_view_arg,
        ros2_manager_node,
        OpaqueFunction(function = rqt_view_node_bringup),
    ])


def rqt_view_node_bringup(context, *args, **kwargs):

    namespace = LaunchConfiguration('web_gui_namespace').perform(context)

    rqt_view_node = Node(
        namespace=LaunchConfiguration('web_gui_namespace'),
        package="rqt_image_view",
        executable="rqt_image_view",
        name="qrcode_viewer",
        arguments=[("/" if (len(namespace) == 0) else ("/" + namespace + "/")) + "portal_url_qrcode"],
        condition=IfCondition(LaunchConfiguration("qrcode_view")),
    )

    return [rqt_view_node]