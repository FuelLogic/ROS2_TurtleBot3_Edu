
import math
import time
import rclpy

from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import TwistStamped, Vector3Stamped
from sensor_msgs.msg import LaserScan


class PersonFollower(Node):

    def __init__(self):
        super().__init__('person_follower')

        self.declare_parameter('enable_motion', False)
        self.declare_parameter('stop_ratio', 0.0)

        self.enabled = self.get_parameter(
            'enable_motion').value

        self.stop_ratio = self.get_parameter(
            'stop_ratio').value

        self.create_subscription(
            Vector3Stamped,
            '/person_target',
            self.person_callback,
            1
        )

        self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            qos_profile_sensor_data
        )

        # ROS 2 Jazzy: TwistStamped
        self.cmd_pub = self.create_publisher(
            TwistStamped, '/cmd_vel', 10
        )

        self.target = None
        self.last_target = 0.0
        self.last_scan = 0.0

        self.front_distance = 0.0
        self.nearest_distance = 0.0

        self.started = False
        self.lockout = False

        self.create_timer(0.1, self.control_callback)

        self.get_logger().info('Person Follower Started')


    def person_callback(self, msg):

        self.last_target = time.monotonic()

        if msg.vector.z >= 0.6:

            self.target = (
                msg.vector.x,
                msg.vector.y
            )

        else:

            self.target = None

            if self.started:
                self.lockout = True


    def scan_callback(self, msg):

        front = []
        all_ranges = []

        for i, distance in enumerate(msg.ranges):

            if math.isinf(distance) and distance > 0:
                distance = msg.range_max

            if not (
                math.isfinite(distance)
                and msg.range_min <= distance <= msg.range_max
            ):
                continue

            angle = msg.angle_min + i * msg.angle_increment
            angle = math.atan2(
                math.sin(angle), math.cos(angle)
            )

            all_ranges.append(distance)

            if abs(angle) <= math.radians(25):
                front.append(distance)

        self.front_distance = min(front, default=0.0)
        self.nearest_distance = min(all_ranges, default=0.0)

        self.last_scan = time.monotonic()


    def control_callback(self):

        if not self.enabled:
            return

        # ROS 2 Jazzy: TwistStamped
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()

        cmd = msg.twist

        now = time.monotonic()

        # 검출 실패 또는 센서 통신 중단 시 정지
        if (
            self.target is None
            or now - self.last_target > 0.8
            or now - self.last_scan > 0.5
        ):

            if self.started:
                self.lockout = True

            self.cmd_pub.publish(msg)
            return

        # 정지 거리 미설정 또는 추종 대상 상실
        if self.lockout or self.stop_ratio <= 0.0:

            self.cmd_pub.publish(msg)
            return

        self.started = True
        error, ratio = self.target

        # 사람과의 거리가 충분히 가까우면 정지
        if ratio >= self.stop_ratio:

            self.cmd_pub.publish(msg)
            return

        # 주변 장애물이 가까우면 정지
        if self.nearest_distance <= 0.45:

            self.cmd_pub.publish(msg)
            return

        # 사람의 방향으로 회전
        if abs(error) > 0.10:

            cmd.angular.z = max(
                -0.20, min(0.20, -0.8 * error)
            )

        # 사람의 방향으로 전진
        elif self.front_distance > 1.0:

            cmd.linear.x = 0.04
            cmd.angular.z = -0.8 * error

        # TwistStamped 메시지 발행
        self.cmd_pub.publish(msg)


def main():

    rclpy.init()
    node = PersonFollower()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:

        if rclpy.ok():

            stop_msg = TwistStamped()

            stop_msg.header.stamp = (
                node.get_clock().now().to_msg()
            )

            node.cmd_pub.publish(stop_msg)

        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
