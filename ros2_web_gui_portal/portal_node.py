import os

import threading
import yaml
import numpy as np
from subprocess import Popen, DEVNULL

import rclpy
from rclpy.node import Node

from cv_bridge import CvBridge

from .fast_api_protocol import FastAPIProtocol
from . import network_address_manager

from ament_index_python.packages import get_package_share_directory

from std_msgs.msg import String
from sensor_msgs.msg import Image


class PortalNode(Node):

    def __init__(self):
        super().__init__('ros2_web_gui_node')

        self.bridge = CvBridge()

        pkg_share = get_package_share_directory('ros2_web_gui_portal')

        self.declare_parameter('browser_name', "ROS 2 Web GUI")
        self.declare_parameter('web_portal_config_file', os.path.join(pkg_share, "config", "gui_topics.yaml"))
        self.declare_parameter('web_portal_port', 9000)
        self.declare_parameter("ui_bringup", False)
        self.declare_parameter("wait_for_subscribers", False)

        browser_name = self.get_parameter("browser_name").get_parameter_value().string_value
        config_file = self.get_parameter('web_portal_config_file').get_parameter_value().string_value
        port = self.get_parameter('web_portal_port').get_parameter_value().integer_value
        wait_for_subscribers = self.get_parameter("wait_for_subscribers").get_parameter_value().bool_value

        host = network_address_manager.get_ipaddress()

        self.gui_config = self.load_config(config_file)

        # GUI information
        self.gui_urls = {}

        # Subscribers
        self.subscribers = []

        self.qos_policy = rclpy.qos.QoSProfile(
            history=rclpy.qos.HistoryPolicy.SYSTEM_DEFAULT,
            reliability=rclpy.qos.ReliabilityPolicy.SYSTEM_DEFAULT,
            durability=rclpy.qos.DurabilityPolicy.TRANSIENT_LOCAL,
            depth=1
        )

        self.create_gui_subscribers()

        if (wait_for_subscribers):
            # wait for a moment to ensure that the subscribers are set up before starting the FastAPI server
            self.get_logger().info('Waiting for subscribers to be set up...')
            while (len(self.subscribers) != len(self.gui_urls)):
                rclpy.spin_once(self, timeout_sec=3.0)
                self.get_logger().info(f'\033[93mSubscribers set up: {len(self.gui_urls)}/{len(self.subscribers)}\033[0m')

        # FastAPI
        self.fast_api_protocol = FastAPIProtocol()
        self.app = self.fast_api_protocol.create_fastapi_app(self.gui_urls, browser_name)

        # Start FastAPI server
        self.server_thread = threading.Thread(
            target=self.fast_api_protocol.run_web_server,
            args=(self.app, host, port),
            daemon=True
        )

        self.server_thread.start()
        self.publish_qrcode_image(host, port)

    def load_config(self, config_file):
        self.get_logger().info(f'Loading GUI configuration: {config_file}')

        try:
            with open(config_file, 'r', encoding='utf-8') as file:
                data = yaml.safe_load(file)

        except Exception as e:
            self.get_logger().error(
                f'Failed to load config file: {e}'
            )
            return {}

        return data.get('guis', [])

    def create_gui_subscribers(self):

        for gui in self.gui_config:
            name = gui.get('gui_display_label')
            topic = gui.get('url_topic_name')

            if not name or not topic:
                self.get_logger().warning('Invalid GUI configuration. Both name and topic are required.')
                continue

            subscriber = self.create_subscription(
                String,
                topic,
                lambda msg, name=name: self.url_callback(msg, name),
                self.qos_policy
            )

            self.subscribers.append(subscriber)

            self.get_logger().info(f'GUI registered: {name} ({topic})')

    def url_callback(self, msg, name):
        url = msg.data

        self.gui_urls[name] = url

        self.get_logger().info(f'[{name}] URL received: {url}')

    def publish_qrcode_image(self, host, port):

        url_link_pub = self.create_publisher(String, "portal_url_link", self.qos_policy)
        url_qr_pub = self.create_publisher(Image, "portal_url_qrcode", self.qos_policy)

        url = "http://" + str(host) + ":" + str(port)
        qrcode_file = os.path.join(get_package_share_directory("ros2_web_gui_portal"), "img", "qrcode.png")

        img = network_address_manager.create_qrcode(url, qrcode_file)
        cv_img = np.array(img).astype(np.uint8) * 255
        ros_img = self.bridge.cv2_to_imgmsg(cv_img, encoding="mono8")

        # Publish URL String and QRcode Image
        url_link_pub.publish(String(data=url))
        url_qr_pub.publish(ros_img)

        if (self.get_parameter("ui_bringup").get_parameter_value().bool_value):
            Popen(["xdg-open", url], stderr=DEVNULL) # bringup the engine



def main(args=None):
    rclpy.init(args=args)

    node = PortalNode()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()