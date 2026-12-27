# TurtleBot3 Waffle 사람 추종 실습

**FuelLogic 응용 실습 02** · Ubuntu 22.04 · ROS 2 Humble · YOLO11n · OpenCV

TurtleBot3의 카메라 영상을 노트북에서 확인하고, 화면에 사람 한 명이 검출되면 그 위치와 크기를 이용해 로봇의 회전과 전진을 결정합니다. 먼저 검출기만 실행해서 `/person_target`을 관찰합니다. 그다음 바퀴를 띄운 상태에서 속도 명령을 검증합니다.

**기본 실습은 LiDAR를 사용하는 제어기**로 진행합니다. 카메라 전용 제어기는 장애물 거리를 검사하지 않으므로 바퀴를 고정한 비교 실습에만 사용합니다. 두 제어기는 같은 노드 이름과 속도 토픽을 사용하므로 한 번에 하나만 실행하세요.

## 1. 파일과 실행 위치

| 파일 | 실행 위치 | 역할 |
|---|---|---|
| [person_detector.py](./person_detector.py) | PC, Python 가상환경 | 압축 영상에서 사람을 검출하고 `/person_target`을 발행합니다. |
| [person_follower.py](./person_follower.py) | PC, ROS 2 Python | 검출 결과와 LiDAR를 함께 사용해 `/cmd_vel`을 발행합니다. |
| [person_follower_camera.py](./person_follower_camera.py) | PC, ROS 2 Python | 검출 결과만 사용해 속도를 계산하는 비교용 제어기입니다. |

이 폴더를 Git 저장소에 올릴 때는 README와 Python 파일 3개를 함께 둡니다. 가상환경과 모델 파일은 각 실습 PC에서 준비합니다. 문서의 경로는 `~/person_follow_demo` 기준입니다.

| 터미널 | 장치 | 실행 내용 |
|---|---|---|
| T1 | SBC, SSH | TurtleBot3 Bringup 및 LiDAR |
| T2 | SBC, SSH | 기존 카메라 발행 노드 |
| T3 | PC, GUI | 영상 확인 후 사람 검출기 실행 |
| T4 | PC | 토픽, 메시지, 속도 명령 관찰 |
| T5 | PC | 제어기 한 개 실행 |

## 2. ROS 2 환경 및 카메라 준비

각 터미널에서 ROS 환경을 불러오고 같은 실습조의 PC와 SBC에 동일한 도메인 번호를 지정합니다. 30은 예시입니다. 서로 다른 조는 다른 번호를 사용합니다.

```bash
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=30
```

**T1 · SBC**의 Bringup이 이미 실행 중이라면 유지합니다. 신규 실행 시 실제 설치 경로와 모델을 확인합니다. 아래는 Waffle과 LDS-02 예시입니다. Waffle Pi의 모델 값은 `waffle_pi`입니다.

```bash
source ~/turtlebot3_ws/install/setup.bash
export TURTLEBOT3_MODEL=waffle
export LDS_MODEL=LDS-02
ros2 launch turtlebot3_bringup robot.launch.py
```

**T2 · SBC**에서 실제 장비에 설치한 카메라 드라이버를 실행합니다. V4L2 구성이면 다음 명령을 사용합니다. 실행 중인 카메라 노드를 중복으로 시작하지 않습니다.

```bash
ros2 run v4l2_camera v4l2_camera_node
```

**T3 · PC**에서 뷰어와 압축 플러그인을 준비합니다.

```bash
sudo apt update
sudo apt install ros-humble-rqt-image-view ros-humble-compressed-image-transport
ros2 topic list -t | grep image
ros2 topic info /image_raw/compressed -v
ros2 topic hz /image_raw/compressed
```

매뉴얼의 영상 토픽은 `/image_raw/compressed`입니다. 타입이 `sensor_msgs/msg/CompressedImage`이고 수신 주기가 반복 출력되는지 확인합니다. `hz`와 `echo`는 지속 실행되므로 Ctrl+C로 끝낸 뒤 다음 명령을 실행합니다.

### RQT에서 영상 확인

```bash
ros2 pkg executables rqt_image_view
ros2 run image_transport list_transports
ros2 run rqt_image_view rqt_image_view
```

뷰어에서 기본 영상 토픽 `/image_raw`와 compressed 전송 방식을 선택합니다. UI에 압축 항목이 별도로 보이면 compressed 플러그인으로 구독하는지 확인합니다. 매뉴얼의 `command not found` 사례는 `ros2 run`으로 실행 단계까지 진행했습니다. 압축 토픽을 일반 Image로 구독하면 `incompatible type`이 발생할 수 있습니다. 해당 로그의 `invalid allocator`는 구독 오류 뒤에 나타났습니다.

저장된 뷰어 설정을 초기화할 필요가 있을 때만 아래 명령을 사용합니다.

```bash
ros2 run rqt_image_view rqt_image_view --clear-config
```

압축 구독 오류가 계속되면 PC의 별도 터미널에서 압축을 풀고, 뷰어에서 `/image_raw_decoded`를 선택합니다.

```bash
ros2 run image_transport republish compressed raw --ros-args \
  -r in/compressed:=/image_raw/compressed \
  -r out:=/image_raw_decoded
```

다른 PC 터미널에서 `ros2 topic info /image_raw_decoded`와 `ros2 topic hz /image_raw_decoded`로 일반 Image 타입과 수신 주기를 확인합니다. 이 변환은 뷰어용입니다. Python 검출기는 계속 압축 영상을 사용합니다.

## 3. PC에서 Python과 YOLO11n 준비

기존 환경을 쓰는 경우 `cd ~/person_follow_demo` 후 `source venv/bin/activate`를 실행합니다. 새 PC에서는 ROS 2 환경을 먼저 불러온 뒤 시스템 패키지를 공유하는 가상환경을 만듭니다.

```bash
cd ~/person_follow_demo
sudo apt install python3-venv
/usr/bin/python3 -m venv --system-site-packages venv
source venv/bin/activate
python -m pip install 'numpy==1.26.4' 'opencv-python==4.11.0.86' 'ultralytics==8.4.260'
```

제공된 환경은 Python 3.10.12, PyTorch 2.14.1+cpu, Ultralytics 8.4.260입니다. 코드에서 추론 장치는 CPU로 지정합니다. 모델을 실행하는 작업 폴더에 `yolo11n.pt`가 있어야 합니다. 보유한 파일을 복사하거나 인터넷이 연결된 준비 단계에서 Ultralytics로 모델을 불러옵니다.

```bash
python -c "import cv2, numpy, rclpy, ultralytics; print(cv2.__version__)"
python -c "from ultralytics import YOLO; YOLO('yolo11n.pt')"
ls -lh yolo11n.pt
echo "$DISPLAY"
```

검출기는 OpenCV 창을 사용합니다. GUI가 있는 노트북에서 실행하세요. Python 모듈을 찾지 못하면 `which python`, ROS 환경 및 가상환경을 먼저 확인합니다.

## 4. 사람 검출과 대상 메시지 확인

**T3 · PC**에서 검출기만 실행합니다. 이 노드는 속도 명령을 보내지 않습니다.

```bash
cd ~/person_follow_demo
source venv/bin/activate
python person_detector.py
```

기본 구독 이름은 `image_raw/compressed`입니다. 실제 영상이 `/camera/image_raw/compressed`에 들어온다면 위 명령 대신 다음 리매핑을 사용합니다.

```bash
python person_detector.py --ros-args \
  -r image_raw/compressed:=/camera/image_raw/compressed
```

**T4 · PC**에서 출력 메시지를 확인합니다.

```bash
ros2 topic info /person_target -v
ros2 topic echo /person_target
ros2 topic hz /person_target
```

`Person Detection` 창의 녹색 선은 영상 중심입니다. 검출 상자와 `/person_target`의 값을 비교합니다. 이 메시지는 `geometry_msgs/msg/Vector3Stamped`이며 세 값은 다음과 같습니다.

| 필드 | 계산 | 의미 |
|---|---|---|
| `vector.x` | `(center_x - width / 2) / (width / 2)` | 가로 중심 오차. 음수는 왼쪽, 양수는 오른쪽입니다. |
| `vector.y` | `(x2 - x1) / width` | 영상 너비 중 사람 상자의 비율입니다. |
| `vector.z` | `boxes.conf[0]` | 검출 신뢰도입니다. 제어기는 0.6 이상을 사용합니다. |

예를 들어 너비 640 px 영상에서 상자의 좌우가 320 px와 480 px이면 중심은 400 px입니다. 오차는 +0.25이고 상자 비율은 0.25입니다. 비율 0.25는 영상 너비의 25%를 뜻합니다. 실제 거리와의 관계는 카메라, 자세, 사람의 크기에 따라 달라집니다.

### 검출기가 유효한 대상을 고르는 조건

- 영상 구독은 BEST_EFFORT, 대기열 깊이 1입니다. 압축 바이트를 OpenCV로 디코딩합니다.
- YOLO11n은 CPU에서 `classes=[0]`, `conf=0.6`, `imgsz=320`으로 사람을 검출합니다. 상자 계산에는 원본 영상 너비를 사용합니다.
- 검출 상자가 정확히 하나이고 `x1 > 5`, `x2 < width - 5`이며 콜백 시작부터 조건 검사까지 0.7초 미만이어야 합니다.
- 조건을 통과하지 못하면 0 벡터를 발행합니다. 디코딩 결과가 `None`이면 해당 프레임에서 발행 없이 반환합니다.
- 각 프레임에서 사람 수를 다시 판정합니다. 개인 식별 ID가 없어 한 명이 다른 사람으로 바뀌면 대상도 바뀔 수 있습니다.

## 5. 제어기 비교와 속도 계산

두 제어기의 이름은 `/person_follower`입니다. 0.1초마다 속도를 계산하며 `enable_motion=False`, `stop_ratio=0.0`으로 시작합니다. 매개변수는 시작 시 읽으므로 값을 바꾸려면 노드를 다시 실행합니다.

| 조건 | LiDAR 제어기 | 카메라 전용 제어기 |
|---|---|---|
| 이동 비활성화 | 타이머에서 속도 발행 없이 반환 | 0 속도를 계속 발행 |
| 대상 없음 또는 수신 지연 0.8초 초과 | 정지. 추종 시작 이후에는 잠금 | 정지. 재검출 시 재개 가능 |
| 스캔 지연 0.5초 초과 | 정지. 추종 시작 이후에는 잠금 | 스캔을 사용하지 않음 |
| `stop_ratio <= 0` 또는 `ratio >= stop_ratio` | 정지 | 정지 |
| 전체 최소 거리 0.45 m 이하 | 회전과 전진 모두 차단 | 거리 검사 없음 |
| 절대 오차 0.10 초과 | 제자리 회전 | 제자리 회전 |
| 절대 오차 0.10 이하 | 전방 최소 거리 1.0 m 초과 시 전진 | 전진 |

LiDAR 제어기는 정면 0° 기준 ±25°의 최소 거리와 전체 유효 스캔의 최소 거리를 별도로 계산합니다. 양의 무한대는 최대 거리로 처리하고 NaN과 범위 밖 값은 제외합니다. 해당 구간에 유효값이 없으면 최소 거리는 0입니다. LiDAR의 0° 방향이 실물 정면인지 확인하세요.

회전 속도 `angular.z`는 `-0.8 × error`를 ±0.20 rad/s 범위로 제한합니다. 전진할 때 `linear.x`는 0.04 m/s이며 방향을 같은 비례식으로 보정합니다. 예를 들어 오차 +0.05일 때 전진 조건을 만족하면 각속도는 −0.04 rad/s입니다.

**잠금 조건**은 실제 바퀴가 움직였는지와 관계없이 적용됩니다. LiDAR 제어기는 유효한 대상과 센서, 양수 기준값을 확인한 뒤 `started=True`로 바꿉니다. 그 뒤 대상을 잃거나 수신 지연 조건에 걸리면 `lockout=True`로 유지합니다. 재개하려면 안전 정지 후 노드를 다시 실행합니다. 목표 비율 도달과 거리 제한만으로는 잠금이 걸리지 않아 조건이 바뀌면 다시 움직일 수 있습니다.

## 6. 실물 시험 절차

1. 지도자 감독 아래 공간을 비우고 현장 정지 수단을 준비합니다. 첫 시험은 바퀴가 지면에 닿지 않도록 로봇을 안정적으로 고정합니다.
2. Teleop, Nav2, ArUco 등 다른 속도 명령 발행자를 종료합니다. T4에서 `ros2 topic info /cmd_vel -v`로 구동 노드의 구독과 다른 발행자를 확인합니다.
3. T4에서 `ros2 topic hz /scan`과 `ros2 topic hz /person_target`을 각각 확인합니다. 영상 방향과 LiDAR 전방을 확인합니다.
4. 로봇을 정지시킨 상태에서 원하는 위치에 한 명이 서고 `vector.y`를 여러 번 기록합니다. 실험에 맞는 양수 기준값을 정합니다.
5. T4에서 `ros2 topic echo /cmd_vel`을 실행해 속도를 관찰합니다. T5에서 아래 제어기를 실행합니다.

**T5 · PC, LiDAR 제어기**  
아래 0.25는 실행 예시입니다. 실습에서 측정한 기준으로 바꾸세요.

```bash
cd ~/person_follow_demo
/usr/bin/python3 person_follower.py --ros-args \
  -p enable_motion:=true \
  -p stop_ratio:=0.25
```

**카메라 전용 비교 실습**  
LiDAR 제어기를 종료한 후 바퀴를 고정한 상태에서만 실행합니다. 아래 명령은 기본 비활성 상태에서 0 속도 발행을 확인하는 방법입니다.

```bash
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=31
```

```bash
/usr/bin/python3 person_follower_camera.py
```
or
```bash
cd ~/person_follow_demo
source venv/bin/activate
```
```bash
python3 person_follower_camera.py \
  --ros-args \
  -p enable_motion:=true \
  -p stop_ratio:=0.50
```
```bash
ros2 topic echo /person_target
ros2 topic echo /cmd_vel
```


제어를 끝낼 때는 T5에서 Ctrl+C를 누르고 실제 정지 여부를 확인합니다. 두 제어기 모두 정상 종료 시 ROS가 살아 있으면 0 속도를 한 번 발행합니다. 프로세스 정지나 통신 장애로 명령이 전달되지 않으면 현장 정지 수단을 사용하세요. 수신 지연 판단은 콜백의 로컬 시각을 사용하며 카메라 촬영 시점부터의 전체 지연을 보장하지 않습니다.

## 7. 문제 해결

| 증상 | 확인 방법 |
|---|---|
| 영상 창이 열리지 않음 | GUI 환경, 압축 토픽 타입과 Hz, 모델 파일을 확인합니다. 첫 영상 처리 후 창이 열립니다. |
| 상자는 보이지만 대상 값이 0 | 검출 인원, 좌우 5 px 여유, 콜백 처리 시간 0.7초 조건을 확인합니다. |
| 대상 값은 정상이나 주행하지 않음 | 시작 옵션, 목표 비율, 전방과 전체 최소 거리, 스캔 수신 및 잠금을 확인합니다. |
| 검출이 복구돼도 주행하지 않음 | LiDAR 제어기의 잠금 상태일 수 있습니다. 안전 정지 후 제어기를 재시작합니다. |
| 의도와 반대 방향으로 회전 | 카메라 좌우 반전과 오차의 부호를 확인하고 바퀴를 띄워 재시험합니다. |

```bash
ros2 node info /person_follower
ros2 param get /person_follower enable_motion
ros2 param get /person_follower stop_ratio
ros2 topic info /cmd_vel -v
```

## 8. 검증 결과와 실습 기록

제공된 모델과 가상환경으로 오프라인 JPEG 입력을 시험했습니다. Ultralytics 예제 사진에서 한 명이 검출됐을 때 `x=0.1205`, `y=0.3973`, `z=0.8738`이 발행됐습니다. 두 명이 검출된 사진과 빈 영상에서는 0 벡터를 확인했습니다. 가상 스캔과 대상 메시지를 콜백에 직접 전달해 각 제어기의 속도 출력 9개씩을 확인했습니다. 이 시험은 실물 네트워크와 모터를 사용하지 않았습니다.

| 시험 항목 | 예상 결과 | 실제 관찰 |
|---|---|---|
| 한 명, 중앙 정렬, 기준 비율 미달, 전방 1.0 m 초과 | LiDAR 제어기 x=0.04 m/s | |
| 오차 +0.30, 주변 거리 충분, 기준 비율 미달 | 제자리 회전 z=−0.20 rad/s | |
| 기준 비율 도달 | 두 속도 0 | |
| 전방 1.0 m 이하, 중앙 정렬 | LiDAR 제어기 전진 차단 | |
| 측면 장애물 0.45 m 이하 | LiDAR 제어기 회전·전진 차단 | |
| 추종 시작 후 대상 상실 및 재검출 | LiDAR 제어기 잠금, 카메라 전용은 재개 가능 | |

실물에서 RQT 영상 갱신, 주행 방향, 실제 정지 거리와 통신 중단 시 정지를 별도로 기록합니다.

자료 기준은 FuelLogic TurtleBot3 Camera Image Manual 1–3쪽과 이 저장소의 Python 파일 3개입니다.
