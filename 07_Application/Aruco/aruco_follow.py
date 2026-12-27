import math
import time
import cv2
import numpy as np
import rclpy

from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import CompressedImage, LaserScan
from geometry_msgs.msg import Twist


class ArucoFollower(Node):

    def __init__(self):
        super().__init__('aruco_follower')

        self.declare_parameter('enable_motion', False)
        self.declare_parameter('stop_ratio', 0.0)

        self.enable_motion = self.get_parameter(
            'enable_motion').value
        self.stop_ratio = self.get_parameter(
            'stop_ratio').value

        self.create_subscription(
            CompressedImage,
            '/image_raw/compressed',
            self.image_callback,
            qos_profile_sensor_data
        )

        self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            qos_profile_sensor_data
        )

        self.cmd_pub = self.create_publisher(
            Twist, '/cmd_vel', 10
        )

        self.dictionary = cv2.aruco.getPredefinedDictionary(
            cv2.aruco.DICT_4X4_50
        )

        self.marker = None
        self.last_frame = 0.0
        self.last_scan = 0.0
        self.last_log = 0.0

        self.front = 0.0
        self.nearest = 0.0

        self.ever_seen = False
        self.done = False
        self.search_start = None

        self.create_timer(0.1, self.control_callback)

        self.get_logger().info('ArUco Follower Started')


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
            angle = math.atan2(math.sin(angle), math.cos(angle))

            all_ranges.append(distance)

            if abs(angle) <= math.radians(25):
                front.append(distance)

        self.front = min(front, default=0.0)
        self.nearest = min(all_ranges, default=0.0)
        self.last_scan = time.monotonic()


    def image_callback(self, msg):

        data = np.frombuffer(msg.data, dtype=np.uint8)
        frame = cv2.imdecode(data, cv2.IMREAD_COLOR)

        if frame is None:
            return

        self.last_frame = time.monotonic()
        self.marker = None

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        if hasattr(cv2.aruco, 'ArucoDetector'):
            detector = cv2.aruco.ArucoDetector(self.dictionary)
            corners, ids, _ = detector.detectMarkers(gray)
        else:
            corners, ids, _ = cv2.aruco.detectMarkers(
                gray, self.dictionary
            )

        height, width = frame.shape[:2]
        center_x = width / 2

        if ids is not None:

            cv2.aruco.drawDetectedMarkers(frame, corners, ids)

            for i, marker_id in enumerate(ids.flatten()):

                if marker_id != 0:
                    continue

                points = corners[i][0]

                marker_x = np.mean(points[:, 0])

                marker_width = (
                    np.linalg.norm(points[0] - points[1])
                    + np.linalg.norm(points[3] - points[2])
                ) / 2

                error = (marker_x - center_x) / center_x
                ratio = marker_width / width

                self.marker = (error, ratio)
                self.ever_seen = True

                cv2.circle(
                    frame,
                    (int(marker_x), int(np.mean(points[:, 1]))),
                    5, (0, 0, 255), -1
                )

                cv2.putText(
                    frame,
                    f'ID: 0  Ratio: {ratio:.3f}',
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7, (0, 255, 0), 2
                )

                if time.monotonic() - self.last_log > 1.0:
                    self.get_logger().info(
                        f'ID: 0 | Error: {error:.3f} | '
                        f'Ratio: {ratio:.3f}'
                    )
                    self.last_log = time.monotonic()

                break

        cv2.line(
            frame,
            (int(center_x), 0),
            (int(center_x), height),
            (0, 255, 0), 2
        )

        cv2.imshow('ArUco Detection', frame)
        cv2.waitKey(1)


    def control_callback(self):

        if not self.enable_motion:
            return

        cmd = Twist()
        now = time.monotonic()

        # 센서 통신 중단, 목표 도달 시 정지
        if (
            self.done
            or self.stop_ratio <= 0.0
            or now - self.last_frame > 0.5
            or now - self.last_scan > 0.5
        ):
            self.cmd_pub.publish(cmd)
            return

        # 마커 탐색
        if self.marker is None:

            if not self.ever_seen:

                if self.search_start is None:
                    self.search_start = now

                if (
                    now - self.search_start < 45.0
                    and self.nearest > 0.30
                ):
                    cmd.angular.z = 0.20

        else:
            error, ratio = self.marker

            # 목표 거리 도달
            if ratio >= self.stop_ratio:
                self.done = True

            # 마커 방향 정렬
            elif abs(error) > 0.08:

                if self.nearest > 0.30:
                    cmd.angular.z = float(
                        np.clip(-0.8 * error, -0.30, 0.30)
                    )

            # 마커 방향으로 전진
            elif self.front > 0.38:
                cmd.linear.x = 0.05
                cmd.angular.z = float(-0.8 * error)

        self.cmd_pub.publish(cmd)


def main():

    rclpy.init()
    node = ArucoFollower()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        if rclpy.ok():
            node.cmd_pub.publish(Twist())

        cv2.destroyAllWindows()
        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
