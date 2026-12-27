import time
import cv2
import numpy as np
import rclpy

from ultralytics import YOLO
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import CompressedImage
from geometry_msgs.msg import Vector3Stamped


class PersonDetector(Node):

    def __init__(self):
        super().__init__('person_detector')

        self.model = YOLO('yolo11n.pt')

        qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.BEST_EFFORT
        )

        self.create_subscription(
            CompressedImage,
            'image_raw/compressed',
            self.image_callback,
            qos
        )

        self.publisher = self.create_publisher(
            Vector3Stamped,
            '/person_target',
            1
        )

        self.get_logger().info('Person Detector Started')


    def image_callback(self, msg):

        start = time.monotonic()

        data = np.frombuffer(msg.data, dtype=np.uint8)
        frame = cv2.imdecode(data, cv2.IMREAD_COLOR)

        if frame is None:
            return

        height, width = frame.shape[:2]

        results = self.model.predict(
            frame,
            classes=[0],
            conf=0.6,
            imgsz=320,
            device='cpu',
            verbose=False
        )

        result = results[0]
        boxes = result.boxes

        target = Vector3Stamped()
        target.header.stamp = self.get_clock().now().to_msg()

        # 정확히 한 명이 검출된 경우에만 추종 허용
        if len(boxes) == 1:

            x1, y1, x2, y2 = (
                boxes.xyxy[0].cpu().numpy()
            )

            center_x = (x1 + x2) / 2

            error = (center_x - width / 2) / (width / 2)

            ratio = (x2 - x1) / width

            confidence = float(boxes.conf[0].item())

            # 영상 좌우 경계에 잘리지 않고
            # 추론 지연이 허용 범위인 경우
            if (
                x1 > 5
                and x2 < width - 5
                and time.monotonic() - start < 0.7
            ):
                target.vector.x = float(error)
                target.vector.y = float(ratio)
                target.vector.z = confidence

        self.publisher.publish(target)

        frame = result.plot()

        cv2.line(
            frame,
            (width // 2, 0),
            (width // 2, height),
            (0, 255, 0), 2
        )

        cv2.imshow('Person Detection', frame)
        cv2.waitKey(1)


def main():

    rclpy.init()
    node = PersonDetector()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        cv2.destroyAllWindows()
        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
