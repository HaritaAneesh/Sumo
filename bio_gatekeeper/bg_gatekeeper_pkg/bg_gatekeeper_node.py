"""
Standalone Basal Ganglia ROS 2 Safety Gatekeeper Node.
Fixes the physical LDS-01/02 LiDAR bug where 0.0 / inf / nan beams triggered
permanent false emergency stops under raw min(msg.ranges) < 0.5.
"""

import time
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from vehicle_interfaces.msg import ActionSignal
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan

try:
    from .bio_safety_core import BioTTCShield, filter_lidar_scan
except ImportError:
    from bio_safety_core import BioTTCShield, filter_lidar_scan


class BasalGangliaGatekeeper(Node):
    def __init__(self):
        super().__init__('bg_gatekeeper')
        self.declare_parameter('stop_distance', 0.45)
        self.declare_parameter('perimeter_distance', 0.25)
        self.declare_parameter('tau_crit', 4.5)
        self.declare_parameter('max_linear_vel', 0.22)
        self.declare_parameter('max_angular_vel', 1.2)
        self.declare_parameter('confidence_threshold', 0.5)

        stop_d = float(self.get_parameter('stop_distance').value)
        perim_d = float(self.get_parameter('perimeter_distance').value)
        tau_c = float(self.get_parameter('tau_crit').value)
        self.max_lin = float(self.get_parameter('max_linear_vel').value)
        self.max_ang = float(self.get_parameter('max_angular_vel').value)
        self.conf_thresh = float(self.get_parameter('confidence_threshold').value)

        self.shield = BioTTCShield(stop_dist=stop_d, perimeter_dist=perim_d, tau_crit=tau_c)
        self.d_front = 3.5
        self.d_min_all = 3.5
        self.closing_rate = 0.0
        self.prev_d_front = None
        self.prev_scan_t = None

        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, qos_profile_sensor_data
        )
        self.subscription = self.create_subscription(
            ActionSignal, '/rl_agent/proposed_action', self.listener_callback, 10
        )
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        self.get_logger().info(
            f'BG Gatekeeper Initialized (stop_dist={stop_d:.2f}m, tau_crit={tau_c:.1f}s)'
        )

    def scan_callback(self, msg):
        stats = filter_lidar_scan(
            msg.ranges,
            angle_min=msg.angle_min,
            angle_increment=msg.angle_increment,
            range_min=msg.range_min,
            range_max=msg.range_max,
        )
        now = time.monotonic()
        if self.prev_d_front is not None and self.prev_scan_t is not None:
            dt = max(now - self.prev_scan_t, 1e-3)
            raw_rate = (self.prev_d_front - stats['d_front']) / dt
            self.closing_rate = 0.6 * self.closing_rate + 0.4 * max(min(raw_rate, 2.0), -2.0)

        self.prev_d_front = stats['d_front']
        self.prev_scan_t = now
        self.d_front = stats['d_front']
        self.d_min_all = stats['d_min_all']

    def listener_callback(self, msg):
        if msg.confidence_score < self.conf_thresh:
            self.publisher_.publish(Twist())
            return

        raw_vx = max(0.0, min(float(msg.throttle), self.max_lin))
        raw_wz = max(-self.max_ang, min(float(msg.steering_angle), self.max_ang))

        safe_vx, safe_wz, ttc_s, intervened, reason = self.shield.apply(
            raw_vx=raw_vx,
            raw_wz=raw_wz,
            d_front=self.d_front,
            d_min_all=self.d_min_all,
            closing_rate=self.closing_rate,
            odom_vx=raw_vx,
        )
        if intervened:
            self.get_logger().warn(
                f'Shield Trigger [{reason}]: d_front={self.d_front:.2f}m, TTC={ttc_s:.2f}s -> vx={safe_vx:.2f}'
            )

        cmd = Twist()
        cmd.linear.x = float(safe_vx)
        cmd.angular.z = float(safe_wz)
        self.publisher_.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = BasalGangliaGatekeeper()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        for _ in range(3):
            node.publisher_.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
