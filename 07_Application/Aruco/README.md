# TurtleBot3 Waffle ArUco 마커 추종 실습

FuelLogic 응용 실습 01 · Ubuntu 22.04 · ROS 2 Humble · Python 3 · OpenCV

TurtleBot3가 카메라에서 **ArUco ID 0**을 찾고, 화면 중심에 맞춘 뒤 저속으로 접근하는 실습입니다. 원격 PC는 영상과 LiDAR 스캔을 받아 속도 명령을 계산합니다. 로봇의 Raspberry Pi는 카메라와 주행 장치를 구동합니다.

기본 실행은 **영상 인식 모드**입니다. 실물 주행을 시작하기 전에 인식 결과, 센서 수신 및 정지 조건을 확인하세요.

## 목차

1. [파일 구성](#1-파일-구성)
2. [장비와 실행 환경](#2-장비와-실행-환경)
3. [마커 생성과 인쇄](#3-마커-생성과-인쇄)
4. [센서 연결과 영상 인식](#4-센서-연결과-영상-인식)
5. [추종 제어 원리](#5-추종-제어-원리)
6. [실물 주행 및 정지](#6-실물-주행-및-정지)
7. [문제 해결](#7-문제-해결)
8. [검증 기록](#8-검증-기록)

## 1. 파일 구성

| 파일 | 역할 |
|---|---|
| [aruco_follow.py](./aruco_follow.py) | 영상 및 LiDAR 구독, ID 0 검출, 속도 제어, OpenCV 표시 |
| [generate_marker.py](./generate_marker.py) | OpenCV로 ID 0 마커 PNG 생성 |
| [aruco_id_0.png](./aruco_id_0.png) | 인쇄용 원본 마커 |
| [manual_cam](./manual_cam) | PC의 RQT 및 로봇의 V4L2 카메라 실행 메모. 장치별 명령을 따로 사용합니다. |

이 폴더를 그대로 저장소 루트로 사용하면 README의 상대 링크가 유지됩니다. 아래 명령은 PC에 폴더를 `~/aruco_demo`로 저장한 예시입니다. 다른 위치에 저장했다면 해당 폴더로 이동하세요.

**코드 기준**은 이 폴더의 Python 파일입니다. PDF 부록에는 시작 시 대기 창과 상태 문구를 표시하는 버전이 실려 있습니다. 현재 코드에서는 첫 영상이 정상적으로 디코딩된 뒤 창이 열립니다. 마커 파일명은 `aruco_id_0.png`입니다.

## 2. 장비와 실행 환경

| 장치 | 필요 환경 | 역할 |
|---|---|---|
| 로봇 SBC | Raspberry Pi, Ubuntu Server 22.04, ROS 2 Humble Base, TurtleBot3 Bringup, OpenCR, LiDAR, 카메라 드라이버 | 영상·스캔 발행, 속도 명령 수신 |
| 원격 PC | Ubuntu Desktop 22.04, ROS 2 Humble, GUI, 시스템 Python 3, NumPy, OpenCV ArUco | 마커 검출, 영상 표시, 속도 계산 |
| 인쇄물 | DICT_4X4_50의 ID 0, 흰 여백 포함 | 추종 대상 |

PC와 SBC를 같은 LAN에 연결하고 같은 `ROS_DOMAIN_ID`를 사용합니다. 아래의 30은 실습 예시입니다. 여러 조는 각자 다른 ID를 배정합니다. SSH 연결은 원격 터미널을 제공하고 ROS 2 DDS는 센서와 속도 메시지를 전달합니다.

### SBC에서 로봇과 카메라 시작

아래 공통 환경을 **각 SSH 터미널**에서 먼저 불러옵니다. 워크스페이스 경로는 실제 설치 위치로 바꾸세요. Waffle Pi는 `waffle_pi`를 사용하고 LiDAR 모델도 실물에 맞춥니다.

```bash
source /opt/ros/humble/setup.bash
source ~/turtlebot3_ws/install/setup.bash
export ROS_DOMAIN_ID=30
export TURTLEBOT3_MODEL=waffle
export LDS_MODEL=LDS-02
```

**T1 · SBC**에서 Bringup을 유지합니다.

```bash
ros2 launch turtlebot3_bringup robot.launch.py
```

**T2 · SBC**에서 카메라를 실행합니다. 아래는 `manual_cam`의 V4L2 예시입니다. 다른 카메라는 해당 드라이버를 사용하세요. 이미 실행 중인 노드는 한 번만 구동합니다.

```bash
ros2 run v4l2_camera v4l2_camera_node
```

V4L2 패키지가 없는 경우 SBC에서 `sudo apt install ros-humble-v4l2-camera ros-humble-compressed-image-transport`로 준비합니다. 장치별 영상 토픽과 압축 출력은 4절에서 확인합니다.

### PC에서 Python 환경 확인

**T3 · PC 로컬 터미널**에서 실행합니다. 새 터미널을 열 때마다 ROS 환경과 도메인을 다시 설정합니다.

```bash
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=30
cd ~/aruco_demo
echo "$DISPLAY"
/usr/bin/python3 -c "import cv2, numpy, rclpy; print(cv2.__version__, hasattr(cv2, 'aruco'))"
```

OpenCV 버전과 `True`가 표시되어야 합니다. 시스템 Python에서 모듈이 누락되면 아래 패키지를 설치하고 다시 확인합니다.

```bash
sudo apt update
sudo apt install python3-opencv python3-numpy ros-humble-compressed-image-transport
```

Conda 환경에서 `rclpy` 또는 `cv2`를 불러오지 못하면 `conda deactivate` 후 ROS 환경을 다시 불러옵니다. 이 문서는 `/usr/bin/python3`를 기준으로 합니다.

## 3. 마커 생성과 인쇄

**PC**에서 마커를 다시 생성할 수 있습니다. 같은 이름의 파일에 덮어쓰므로 인쇄용 원본을 그대로 사용할 때는 이 단계가 필요 없습니다.

```bash
/usr/bin/python3 generate_marker.py
```

![DICT_4X4_50 ID 0 마커](./aruco_id_0.png)

- 검은 마커는 600 × 600 px입니다. 상하좌우에 흰 여백 100 px씩을 더해 전체 크기는 800 × 800 px입니다.
- 정사각형 비율과 흰 여백을 유지해 출력합니다. 평평한 판에 고정하고 밝은 조명에서 카메라 정면에 둡니다.
- 같은 ID의 마커는 한 장만 사용합니다. 여러 개가 보이면 코드가 처음 찾은 ID 0을 선택합니다.

## 4. 센서 연결과 영상 인식

### 토픽 및 메시지 확인

**PC**에서 다음 명령을 한 줄씩 실행합니다. `hz`는 계속 실행되므로 주기를 확인한 후 Ctrl+C로 종료하고 다음 명령을 실행합니다.

```bash
ros2 topic list -t | grep -E 'image|scan|cmd_vel'
ros2 topic info /image_raw/compressed -v
ros2 topic hz /image_raw/compressed
ros2 topic hz /scan
ros2 topic info /cmd_vel -v
```

| 토픽 | 타입 | 확인할 내용 |
|---|---|---|
| `/image_raw/compressed` | `sensor_msgs/msg/CompressedImage` | 압축 영상이 연속 수신되는지 확인 |
| `/scan` | `sensor_msgs/msg/LaserScan` | LiDAR 주기와 전방 0° 방향 확인 |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | 로봇 구독자와 다른 속도 발행자 확인 |

두 센서의 구독에는 `qos_profile_sensor_data`를 사용합니다. 토픽 이름만 보이는 경우에도 실제 수신 주기를 확인하세요.

### 움직임을 끄고 인식 시험

```bash
/usr/bin/python3 aruco_follow.py
```

기본값은 `enable_motion=False`, `stop_ratio=0.0`입니다. 제어 타이머가 속도 발행 전에 반환합니다. 노드는 시작 시 `/cmd_vel` 발행자를 생성하며 정상 종료 시 ROS가 살아 있으면 정지 명령을 한 번 보냅니다. 다른 주행 프로그램을 먼저 종료하세요.

1. 터미널에서 `ArUco Follower Started`를 확인합니다.
2. 첫 영상이 도착하면 `ArUco Detection` 창에서 녹색 세로 중심선을 확인합니다.
3. ID 0을 비추면 검출 테두리, 빨간 중심점, `ID: 0  Ratio: ...`가 보입니다. 터미널에는 검출 중 약 1초 간격으로 Error와 Ratio가 표시됩니다.
4. 마커를 좌우로 움직이며 Error의 부호를 확인합니다. 가까이 가져오면서 Ratio의 변화를 비교합니다.

실제 압축 토픽이 `/camera/image_raw/compressed`인 경우에는 **현재 코드의 구독 이름을 실제 토픽으로** 연결합니다.

```bash
/usr/bin/python3 aruco_follow.py --ros-args \
  -r /image_raw/compressed:=/camera/image_raw/compressed
```

PDF 6쪽의 리매핑은 수정 전 코드 기준입니다. 현재 기본 구독 이름은 `/image_raw/compressed`입니다.

## 5. 추종 제어 원리

### 영상에서 방향과 크기 계산

`image_callback()`은 압축 바이트를 OpenCV 영상으로 디코딩하고 회색조로 바꿉니다. OpenCV 버전에 따라 `ArucoDetector` 또는 `detectMarkers`를 사용합니다. 검출된 마커 중 ID 0의 네 꼭짓점으로 중심과 너비를 구합니다.

```python
center_x = width / 2
marker_x = np.mean(points[:, 0])
marker_width = (
    np.linalg.norm(points[0] - points[1])
    + np.linalg.norm(points[3] - points[2])
) / 2
error = (marker_x - center_x) / center_x
ratio = marker_width / width
```

| 값 | 해석 | 예시 |
|---|---|---|
| Error | 화면 중앙에서 벗어난 가로 위치를 화면 반 너비로 나눈 값 | 640 px 영상에서 중심이 400 px이면 +0.25. 오른쪽으로 회전 |
| Ratio | 위·아래 변 길이의 평균을 영상 너비로 나눈 값 | 640 px 영상에서 마커 너비 160 px이면 0.25 |

**Ratio 0.25는 화면 너비의 25%**입니다. 거리 단위는 없습니다. 카메라 위치, 렌즈, 출력 크기와 마커 기울기에 따라 같은 비율의 실제 거리가 달라집니다. 정지 상태에서 원하는 위치에 마커를 놓고 여러 번 관찰해 기준값을 정하세요.

### LiDAR와 제어 우선순위

`scan_callback()`은 각도를 −π부터 π 사이로 정리하고 0°를 기준으로 ±25° 안의 최소값을 `front`, 전체 유효 스캔의 최소값을 `nearest`로 저장합니다. 양의 무한대는 센서 최대 거리로 처리하고 범위 밖 값과 NaN은 제외합니다. 해당 구간에 유효값이 없으면 0입니다.

`control_callback()`은 0.1초마다 새 `Twist`를 만들고 다음 순서로 판단합니다. 속도는 `linear.x`가 m/s, `angular.z`가 rad/s입니다.

| 우선순위 | 조건 | 동작 |
|---:|---|---|
| 1 | `enable_motion=False` | 제어 타이머에서 발행하지 않음 |
| 2 | 목표 도달, `stop_ratio <= 0`, 영상 또는 스캔 갱신이 0.5초 초과 지연 | 두 속도 모두 0 |
| 3 | ID 0을 아직 본 적이 없고 탐색 시작 후 45초 미만, `nearest > 0.30` m | 제자리 회전 +0.20 rad/s |
| 4 | 이전에 검출했으나 현재 보이지 않음 | 정지. 자동 재탐색 없이 재검출 대기 |
| 5 | `ratio >= stop_ratio` | `done=True`로 정지 유지. 새 실습은 재실행 |
| 6 | `abs(error) > 0.08` 및 `nearest > 0.30` m | 제자리 정렬. `-0.8 × error`를 ±0.30 rad/s 범위로 제한 |
| 7 | `abs(error) <= 0.08` 및 `front > 0.38` m | 0.05 m/s 전진, `-0.8 × error`로 방향 보정 |
| 8 | 위 조건에서 이동이 허용되지 않음 | 두 속도 모두 0 |

탐색 시간이 지나도 이후 ID 0을 검출하면 추종할 수 있습니다. 마커를 놓친 뒤 다시 보이면 `done=False`인 동안 추종을 재개할 수 있습니다. 센서가 복구될 때도 움직임이 재개될 수 있습니다.

## 6. 실물 주행 및 정지

**주행 전 점검**

- 교사 감독 아래 빈 공간을 확보하고 현장 전원 차단 수단을 준비합니다. 첫 시험에서는 바퀴를 안전하게 띄워 회전 방향과 정지를 점검합니다.
- Teleop과 Nav2 등 다른 속도 제어기를 종료합니다. `/cmd_vel`의 구독자와 발행자를 확인하고 인식 전용 프로세스를 종료합니다.
- 카메라 좌우 방향, LiDAR의 0° 방향, 전방 및 측면 여유 공간을 확인합니다. LiDAR 평면 밖의 장애물과 실제 제동 거리는 별도 확인이 필요합니다.
- `/cmd_vel` 감시용 PC 터미널을 준비합니다. 명령의 0과 실제 바퀴 정지를 각각 확인합니다.

**T4 · PC 모니터링**에서 실행합니다.

```bash
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=30
ros2 topic echo /cmd_vel
```

**T3 · PC**에서 인식 시험이 끝난 뒤 아래 명령을 실행합니다. 0.25는 예시입니다. 실습에서 확인한 양수 기준값으로 바꾸세요. 매개변수는 노드 시작 시 읽습니다.

```bash
/usr/bin/python3 aruco_follow.py --ros-args \
  -p enable_motion:=true \
  -p stop_ratio:=0.25
```

마커가 보이지 않아도 조건이 맞으면 즉시 탐색 회전할 수 있습니다. 목표 비율에 도달하면 정지 상태를 유지합니다. 종료하려면 T3에서 Ctrl+C를 누른 뒤 실제 바퀴가 멈췄는지 확인합니다. 제어가 응답하지 않으면 현장 정지 수단을 사용합니다.

**제어 한계**  
0.5초는 콜백에서 기록한 수신 시각 기준입니다. 프로세스가 멈추거나 명령 전달 자체가 끊기면 정지 메시지가 전달되지 않을 수 있습니다. 전진 조건은 전방 거리만 검사합니다. 전체 최소 거리는 탐색과 제자리 정렬에서 검사합니다. 별도 장애물 회피와 경로 계획 기능은 없습니다.

## 7. 문제 해결

| 증상 | 확인 및 조치 |
|---|---|
| 시작 로그만 표시됨 | `echo "$DISPLAY"`와 실제 압축 토픽의 `hz`를 확인합니다. 첫 영상 디코딩 전에는 창이 열리지 않습니다. |
| 영상 토픽이 여러 개임 | 각 압축 토픽의 타입과 주기를 조회하고 실제 발행 주소로 리매핑합니다. |
| 영상이 보이는데 ID 0이 없음 | 사전, ID, 여백, 초점, 조명을 확인하고 인쇄물을 정면으로 놓습니다. |
| `cv2.aruco` 또는 `rclpy` 오류 | 시스템 Python과 Humble 환경을 확인합니다. OpenCV의 ArUco 지원 여부를 다시 검사합니다. |
| 영상 디코딩 오류 | 압축 메시지의 `format`과 데이터 유무를 확인합니다. 빈 버퍼는 OpenCV 예외를 일으킬 수 있습니다. |
| 영상은 정상인데 움직이지 않음 | 시작 옵션, 두 센서 수신, 거리 조건, 목표 도달 여부, `/cmd_vel` 구독자를 확인합니다. |
| 마커를 놓치면 멈춤 | 첫 검출 이후에는 자동 탐색하지 않습니다. 실물 정지를 확인한 뒤 마커를 다시 보여 줍니다. |
| 같은 목표에서 재출발하지 않음 | `done=True`는 노드를 재실행할 때까지 유지됩니다. |

```bash
ros2 node info /aruco_follower
ros2 param get /aruco_follower enable_motion
ros2 param get /aruco_follower stop_ratio
ros2 topic info /cmd_vel -v
ros2 topic echo /image_raw/compressed --once --field format
```

RQT로 영상을 별도 확인할 때는 PC에서 `ros2 run rqt_image_view rqt_image_view`를 실행합니다. `manual_cam`의 `--clear-config`는 저장한 UI 설정을 초기화할 때만 사용합니다.

## 8. 검증 기록

| 검증 구분 | 결과 |
|---|---|
| 제공된 매뉴얼의 실습 기록 | `/image_raw/compressed` 약 30 FPS 수신. 구독 토픽 수정 후 ID 0 인식 확인 |
| 이 자료 작성 시 오프라인 확인 | 시스템 OpenCV 4.5.4에서 재생성한 PNG가 제공된 이미지와 픽셀 단위로 일치하고 ID 0으로 검출됨 |
| 합성 입력 시험 | JPEG와 가상 LaserScan으로 콜백을 직접 호출하여 탐색, 정렬, 전진, 장애물 정지, 검출 상실, 재검출, 스캔 지연, 목표 도달, 정지 유지의 9개 속도 출력을 확인함 |
| 실물 검증 필요 | 실제 ROS 2 네트워크, 바퀴 회전 방향, 접근 성공, 정지 거리, 센서 단절 및 실제 정지 |

### 교육생 기록표

| 시험 | 예상 명령 | 관찰값 |
|---|---|---|
| ID 0 미검출, 초기 탐색 허용 | x=0, z=+0.20 | |
| 화면 오른쪽으로 치우침, 주변 거리 충분 | x=0, z<0 | |
| 중앙 정렬, 목표 미달, 전방 0.38 m 초과 | x=0.05, z는 오차에 비례 | |
| 전방 차단 또는 마커 상실 | x=0, z=0 | |
| 목표 비율 도달 | x=0, z=0 유지 | |
| 스캔 지연 또는 영상 지연 | x=0, z=0 | |

각 시험에서 실제 정지 여부와 거리를 기록합니다. 센서 중단 시험은 바퀴를 안전하게 고정한 상태에서 진행하세요.

자료 출처는 FuelLogic TurtleBot3 ArUco Manual 1–8쪽과 이 폴더의 Python 소스입니다.
