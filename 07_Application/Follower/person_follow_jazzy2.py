
import math
import time
import rclpy

from rclpy.node import Node
from geometry_msgs.msg import TwistStamped, Vector3Stamped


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

        # ROS 2 Jazzy 주행 명령 발행
        self.cmd_pub = self.create_publisher(
            TwistStamped,
            '/cmd_vel',
            10
        )

        self.target = None
        self.last_target = 0.0
        self.valid_since = None

        # 제어 주기: 10 Hz
        self.create_timer(0.1, self.control_callback)

        self.get_logger().info(
            'Camera Person Follower Started'
        )

        self.get_logger().info(
            f'Motion: {self.enabled} | '
            f'Stop Ratio: {self.stop_ratio}'
        )


    def person_callback(self, msg):

        now = time.monotonic()

        # 데이터 수신 간격이 길면 재인식 시간 초기화
        if now - self.last_target > 0.8:
            self.valid_since = None

        self.last_target = now

        error = msg.vector.x
        ratio = msg.vector.y
        confidence = msg.vector.z

        # 사람 인식 신뢰도 및 데이터 유효성 확인
        if (
            math.isfinite(error)
            and math.isfinite(ratio)
            and math.isfinite(confidence)
            and confidence >= 0.6
            and ratio > 0.0
        ):

            self.target = (error, ratio)

            if self.valid_since is None:
                self.valid_since = now

        else:

            self.target = None
            self.valid_since = None

        self.get_logger().info(
            f'Error: {error:.3f} | '
            f'Ratio: {ratio:.3f} | '
            f'Confidence: {confidence:.3f}',
            throttle_duration_sec=1.0
        )


    def control_callback(self):

        # ROS 2 Jazzy: TwistStamped
        msg = TwistStamped()

        msg.header.stamp = (
            self.get_clock().now().to_msg()
        )

        cmd = msg.twist

        now = time.monotonic()

        reason = 'STOP'

        # 1. 이동 비활성화
        if not self.enabled:

            reason = 'MOTION DISABLED'

        # 2. 사람 인식 실패
        elif self.target is None:

            self.valid_since = None
            reason = 'NO TARGET'

        # 3. YOLO 데이터 수신 중단
        elif now - self.last_target > 0.8:

            self.target = None
            self.valid_since = None

            reason = 'YOLO TIMEOUT'

        # 4. 안정적인 사람 재인식 확인
        elif (
            self.valid_since is None
            or now - self.valid_since < 0.5
        ):

            reason = 'WAITING FOR TARGET'

        # 5. 정지 비율 미설정
        elif self.stop_ratio <= 0.0:

            reason = 'INVALID STOP RATIO'

        else:

            error, ratio = self.target

            # 6. 목표 비율 도달 시 정지
            if ratio >= self.stop_ratio:

                reason = 'TARGET REACHED'

            # 7. 사람의 방향으로 회전
            elif abs(error) > 0.10:

                cmd.angular.z = float(
                    max(
                        -0.20,
                        min(0.20, -0.8 * error)
                    )
                )

                reason = 'TURNING'

            # 8. 사람 방향으로 전진
            else:

                cmd.linear.x = 0.04

                cmd.angular.z = float(-0.8 * error)

                reason = 'MOVING FORWARD'

        # 주행 명령 발행
        self.cmd_pub.publish(msg)

        # 현재 주행 상태 출력
        self.get_logger().info(
            f'{reason} | '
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

        # 종료 시 정지 명령 발행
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
