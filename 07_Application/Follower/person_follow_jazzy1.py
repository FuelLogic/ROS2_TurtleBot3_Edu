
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

        # YOLO 사람 인식 데이터 구독
        self.create_subscription(
            Vector3Stamped,
            '/person_target',
            self.person_callback,
            1
        )

        # LiDAR 데이터 구독
        self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            qos_profile_sensor_data
        )

        # ROS 2 Jazzy 주행 명령 발행
        self.cmd_pub = self.create_publisher(
            TwistStamped,
            '/cmd_vel',
            10
        )

        self.target = None
        self.last_target = 0.0
        self.last_scan = 0.0

        self.front_distance = 0.0
        self.nearest_distance = 0.0

        self.started = False
        self.lockout = False

        # 10 Hz 제어 주기
        self.create_timer(0.1, self.control_callback)

        self.get_logger().info('Person Follower Started')

        self.get_logger().info(
            f'Motion: {self.enabled} | '
            f'Stop Ratio: {self.stop_ratio}'
        )


    def person_callback(self, msg):

        self.last_target = time.monotonic()

        error = msg.vector.x
        ratio = msg.vector.y
        confidence = msg.vector.z

        # 사람 인식 데이터 출력
        self.get_logger().info(
            f'Error: {error:.3f} | '
            f'Ratio: {ratio:.3f} | '
            f'Confidence: {confidence:.3f}',
            throttle_duration_sec=1.0
        )

        if (
            math.isfinite(error)
            and math.isfinite(ratio)
            and math.isfinite(confidence)
            and confidence >= 0.6
            and ratio > 0.0
        ):

            self.target = (error, ratio)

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
                math.sin(angle),
                math.cos(angle)
            )

            all_ranges.append(distance)

            # 전방 LiDAR 영역: -25 ~ +25도
            if abs(angle) <= math.radians(25):
                front.append(distance)

        self.front_distance = min(front, default=0.0)

        self.nearest_distance = min(
            all_ranges, default=0.0
        )

        self.last_scan = time.monotonic()


    def control_callback(self):

        if not self.enabled:
            return

        # ROS 2 Jazzy 메시지 생성
        msg = TwistStamped()

        msg.header.stamp = (
            self.get_clock().now().to_msg()
        )

        cmd = msg.twist

        now = time.monotonic()

        reason = 'STOP'

        # 1. 사람 인식 실패
        if self.target is None:

            reason = 'NO TARGET'

            if self.started:
                self.lockout = True

        # 2. YOLO 데이터 통신 중단
        elif now - self.last_target > 0.8:

            reason = 'YOLO TIMEOUT'

            if self.started:
                self.lockout = True

        # 3. LiDAR 데이터 통신 중단
        elif now - self.last_scan > 0.5:

            reason = 'LIDAR TIMEOUT'

            if self.started:
                self.lockout = True

        # 4. 추종 대상 상실 후 안전 잠금
        elif self.lockout:

            reason = 'LOCKOUT'

        # 5. 목표 거리 설정 확인
        elif self.stop_ratio <= 0.0:

            reason = 'INVALID STOP RATIO'

        else:

            self.started = True

            error, ratio = self.target

            # 6. 목표 거리 도달
            if ratio >= self.stop_ratio:

                reason = 'TARGET REACHED'

            # 7. 주변 장애물 감지
            elif self.nearest_distance <= 0.45:

                reason = 'OBSTACLE DETECTED'

            # 8. 사람 방향으로 회전
            elif abs(error) > 0.10:

                cmd.angular.z = float(
                    max(
                        -0.20,
                        min(0.20, -0.8 * error)
                    )
                )

                reason = 'TURNING'

            # 9. 사람 방향으로 전진
            elif self.front_distance > 1.0:

                cmd.linear.x = 0.04

                cmd.angular.z = float(-0.8 * error)

                reason = 'MOVING FORWARD'

            else:

                reason = 'FRONT TOO CLOSE'

        # TwistStamped 메시지 발행
        self.cmd_pub.publish(msg)

        # 주행 상태 출력
        self.get_logger().info(
            f'{reason} | '
            f'Front: {self.front_distance:.2f} m | '
            f'Nearest: {self.nearest_distance:.2f} m | '
            f'Linear: {cmd.linear.x:.3f} | '
            f'Angular: {cmd.angular.z:.3f}',
            throttle_duration_sec=1.0
        )


def main():

    rclpy.init()

    node = PersonFollower()

    try:

        rclpy.spin(node)

    except KeyboardInterrupt:

        pass

    finally:

        # 종료 시 정지 명령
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
