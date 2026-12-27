import time
import rclpy

from rclpy.node import Node
from geometry_msgs.msg import Twist, Vector3Stamped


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

        self.cmd_pub = self.create_publisher(
            Twist, '/cmd_vel', 10
        )

        self.target = None
        self.last_target = 0.0

        self.started = False
        self.lockout = False

        self.create_timer(0.1, self.control_callback)

        self.get_logger().info(
            'Camera Person Follower Started'
        )


    def person_callback(self, msg):

        self.last_target = time.monotonic()

        if msg.vector.z >= 0.6:

            self.target = (
                msg.vector.x,
                msg.vector.y
            )

        else:

            self.target = None


    def control_callback(self):

        cmd = Twist()
        now = time.monotonic()

        # 이동 비활성화
        if not self.enabled:
            self.cmd_pub.publish(cmd)
            return

        # 검출 실패 또는 데이터 수신 중단
        if (
            self.target is None
            or now - self.last_target > 0.8
        ):
            self.cmd_pub.publish(cmd)
            return

        # 정지 비율 미설정
        if self.stop_ratio <= 0.0:
            self.cmd_pub.publish(cmd)
            return

        error, ratio = self.target

        # 목표 비율 도달 시 정지
        if ratio >= self.stop_ratio:
            self.cmd_pub.publish(cmd)
            return

        # 방향 정렬
        if abs(error) > 0.10:

            cmd.angular.z = max(
                -0.20,
                min(0.20, -0.8 * error)
            )

        # 전진
        else:

            cmd.linear.x = 0.04
            cmd.angular.z = -0.8 * error

        self.cmd_pub.publish(cmd)


def main():

    rclpy.init()

    node = PersonFollower()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:

        if rclpy.ok():
            node.cmd_pub.publish(Twist())

        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
