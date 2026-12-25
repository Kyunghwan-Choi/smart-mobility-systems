"""Connects aeb.py to the ROS 2 simulator (f1tenth_gym_ros). You do not need to edit this file.

  source /opt/ros/jazzy/setup.bash
  python3 safety_node.py

The topic names are the same as in RoboRacer Lab 2: /scan, /ego_racecar/odom, /drive
"""
import numpy as np
import rclpy
from ackermann_msgs.msg import AckermannDriveStamped
from nav_msgs.msg import Odometry
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import LaserScan

from aeb import EmergencyBrake


class SafetyNode(Node):
    def __init__(self):
        super().__init__("safety_node")
        self.brake = EmergencyBrake()
        self.speed = 0.0
        self.braking = False
        self.drive_pub = self.create_publisher(AckermannDriveStamped, "/drive", 10)
        self.create_subscription(Odometry, "/ego_racecar/odom", self.on_odom, 10)
        self.create_subscription(LaserScan, "/scan", self.on_scan, 10)

    def on_odom(self, msg):
        self.speed = msg.twist.twist.linear.x

    def on_scan(self, msg):
        ranges = np.array(msg.ranges, dtype=float)
        angles = msg.angle_min + np.arange(len(ranges)) * msg.angle_increment
        if self.brake.update(ranges, angles, self.speed) and not self.braking:
            self.braking = True
            self.get_logger().warn(f"braking: speed {self.speed:.2f} m/s, time to collision "
                                   f"{self.brake.ttc:.2f} s, beam {self.brake.beam_deg:.0f} deg")
        if self.braking:
            self.drive_pub.publish(AckermannDriveStamped())   # speed 0
            self.braking = abs(self.speed) > 0.02             # once stopped, the driver has control again


def main():
    rclpy.init()
    node = SafetyNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
