# Gazebo 시뮬레이션 실습 | TurtleBot3 Waffle

Ubuntu 22.04 노트북에서 가상 로봇을 직접 운전해 지도를 만들고, 그 지도로 자율주행합니다. 실제 로봇은 연결하지 않습니다.

| 순서 | 할 일 | 완료 기준 |
|---|---|---|
| A. Gazebo | 패키지 설치, 가상환경 실행, 라이다 확인과 키보드 조작 | /scan이 수신되고 로봇이 움직인 뒤 멈춘다. |
| B. SLAM | Cartographer로 탐색하고 지도를 저장 | map.yaml과 map.pgm이 모두 생긴다. |
| C. Navigation2 | 현재 위치와 목표를 지정하고 경로 관찰 | 로봇이 정한 지점까지 이동한다. |

**처음 실습하면 A부터**, 시뮬레이션을 설치했다면 A-7부터 시작합니다. 같은 월드의 지도가 이미 있다면 C로 이동하세요. 각 창에서 통신 번호는 예시인 30 대신 강사가 정한 번호를 사용하고 다른 조 및 실물 로봇과 구분하세요.

## A. Gazebo 설치와 조작

### A-1. Ubuntu와 ROS 2 준비

이미 Ubuntu 22.04와 ROS 2 Humble을 설치했다면 A-2부터 시작합니다.

1. [Ubuntu 22.04 LTS Desktop 이미지](https://releases.ubuntu.com/22.04/)를 내려받고 [Ubuntu 설치 안내](https://ubuntu.com/tutorials/install-ubuntu-desktop#1-overview)를 따라 설치합니다.
2. [ROS 2 Humble 설치 안내](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html)에 따라 Desktop 버전을 설치합니다.

### A-2. Gazebo, Cartographer, Navigation2 설치

노트북에서 Ctrl + Alt + T로 터미널을 열고 아래 명령을 실행합니다. 앞 수업에서 설치를 마친 항목은 건너뜁니다.

```bash
sudo apt update
sudo apt install 'ros-humble-gazebo-*'
sudo apt install ros-humble-cartographer ros-humble-cartographer-ros
sudo apt install ros-humble-navigation2 ros-humble-nav2-bringup
```

### A-3. 워크스페이스 생성과 GitHub 소스 다운로드

Git이 없으면 먼저 `sudo apt install git`을 실행하세요.

```bash
source /opt/ros/humble/setup.bash
mkdir -p ~/turtlebot3_ws/src
cd ~/turtlebot3_ws/src
```

이미 내려받은 저장소는 건너뜁니다. 마지막 저장소에는 Gazebo 월드와 추가 실습용 Fake Node가 들어 있습니다.

```bash
git clone -b humble https://github.com/ROBOTIS-GIT/DynamixelSDK.git
git clone -b humble https://github.com/ROBOTIS-GIT/turtlebot3_msgs.git
git clone -b humble https://github.com/ROBOTIS-GIT/turtlebot3.git
git clone -b humble https://github.com/ROBOTIS-GIT/turtlebot3_simulations.git
```

### A-4. 내 워크스페이스에서 빌드하기

```bash
sudo apt install python3-colcon-common-extensions
cd ~/turtlebot3_ws
colcon build --symlink-install
```

마지막 Summary에서 빌드가 완료되고 failed 또는 aborted가 없는지 확인합니다.

### A-5. 새 터미널에 환경 설정 적용하기

아래 설정은 한 번만 등록합니다. 이미 ~/.bashrc에 있는 줄은 건너뛰고, 기존 통신 번호가 있다면 해당 줄을 수정합니다. 30은 예시입니다. 실물 로봇이나 다른 조와 겹치지 않는 번호를 사용하세요.

```bash
echo 'source /opt/ros/humble/setup.bash' >> ~/.bashrc
echo 'source /usr/share/gazebo/setup.sh' >> ~/.bashrc
echo 'source ~/turtlebot3_ws/install/setup.bash' >> ~/.bashrc
echo 'export ROS_DOMAIN_ID=30 #TURTLEBOT3' >> ~/.bashrc
source ~/.bashrc
```

### A-6. 빈 월드에서 Waffle 실행하기

```bash
export TURTLEBOT3_MODEL=waffle
ros2 launch turtlebot3_gazebo empty_world.launch.py
```

빈 공간에 Waffle이 보이면 설치가 끝났습니다. 실행한 터미널에서 Ctrl + C로 종료합니다. 지도 작성과 자율주행에는 벽과 기둥이 있는 TurtleBot3 World를 사용합니다.


### A-7. 실습용 터미널 네 개 준비

빈 월드를 종료하고 노트북에서 Ctrl + Alt + T로 창 네 개를 준비합니다. **각 창에서** 아래 명령을 실행합니다.

```bash
source /opt/ros/humble/setup.bash
source /usr/share/gazebo/setup.sh
source ~/turtlebot3_ws/install/setup.bash
export ROS_DOMAIN_ID=30
export TURTLEBOT3_MODEL=waffle
```

### A-8. TurtleBot3 World에서 라이다와 조작 확인

**1번**에서 아래 명령을 실행합니다. 이 창은 지도 저장이 끝날 때까지 유지합니다.

```bash
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
```

![기둥과 벽을 측정하는 Waffle](images/01_gazebo_world.png)

**4번**에서 라이다 데이터가 들어오는지 확인합니다. average rate가 나타나면 4번에서만 Ctrl + C를 누릅니다.

```bash
ros2 topic hz /scan
```

**3번**에서 키보드 조작을 시작합니다.

```bash
ros2 run turtlebot3_teleop teleop_keyboard
```

3번 창을 클릭하고 소문자 w를 한 번 누른 뒤 스페이스바로 멈춥니다. a는 왼쪽, d는 오른쪽 회전입니다. 키를 놓아도 계속 움직일 수 있습니다. 정지 후 3번의 조작 프로그램을 유지하세요.

## B. SLAM으로 직접 지도 만들기

### B-1. Cartographer 실행

**2번**에서 실행합니다. Gazebo의 가상 시계를 사용합니다.

```bash
ros2 launch turtlebot3_cartographer cartographer.launch.py use_sim_time:=True
```

RViz가 열리면 처음에는 주변 일부만 보입니다. 화면이 비어 있다면 4번에서 `ros2 topic list`로 /scan과 /map이 보이는지 확인합니다.

### B-2. 실습장 탐색

1. 3번에서 천천히 회전해 외벽을 찾고 스페이스바로 멈춥니다.
2. 벽과 기둥 사이의 통로를 따라 한 바퀴 이동합니다. 모서리에서 멈추고 방향을 바꿉니다.
3. 기둥 사이를 지나며 처음에 가려졌던 면도 관측합니다.
4. RViz에서 외벽이 이어지고 기둥이 세 줄에 세 개씩 보이면 3번에서 스페이스바로 정지합니다.

### B-3. 지도 저장

**1번과 2번이 실행 중인 상태에서 4번**에 입력합니다. 기존 지도를 보관하려면 먼저 두 파일을 백업합니다.

```bash
mkdir -p ~/maps/sim_waffle
ros2 run nav2_map_server map_saver_cli -f ~/maps/sim_waffle/map
ls -lh ~/maps/sim_waffle/map.yaml ~/maps/sim_waffle/map.pgm
cat ~/maps/sim_waffle/map.yaml
```

**두 파일이 모두 생겨야 다음 단계로 넘어갑니다.** map.pgm은 지도 이미지이고 map.yaml은 이미지 경로와 해상도, 원점을 담습니다. YAML의 image 항목이 저장한 이미지를 가리키는지 확인하세요.

저장 시간이 초과되면 4번에서 `ros2 topic info /map`을 실행하고 Publisher count가 1 이상인지 봅니다. 0이면 2번의 실행 오류를 확인합니다.

### B-4. 자율주행으로 전환

3번 키보드 조작, 2번 Cartographer 순으로 Ctrl + C를 누릅니다. 1번 Gazebo를 유지한다면 아래 내비게이션 3단계에서 같은 월드를 다시 열지 마세요.

## C. 저장한 지도로 Navigation2 자율주행

이전 SLAM 실습에서 생성한 지도를 사용하여 TurtleBot3 Waffle의 현재 위치를 추정하고, RViz2에서 목표 위치를 지정해 로봇이 스스로 이동하도록 합니다.

이번 실습은 키보드로 직접 로봇을 조작하는 방식에서 벗어나 **목표점만 지정하면 로봇이 경로를 계획하고 장애물을 피해 이동하는 과정**을 이해하는 데 목적이 있습니다.

## 실습 목표

- SLAM과 Navigation의 차이를 이해한다.
- 저장한 지도와 LiDAR 데이터를 이용하여 로봇의 현재 위치를 추정한다.
- RViz2에서 초기 위치와 방향을 설정한다.
- 목표 위치를 지정하고 경로 계획 및 자율주행을 확인한다.
- 추가 실습을 통해 Gazebo와 Fake Node의 차이를 이해한다.

## 실습 환경

| 항목 | 환경 |
| --- | --- |
| 운영체제 | Ubuntu Desktop 22.04 LTS |
| ROS 2 | Humble Hawksbill |
| 시뮬레이터 | Gazebo Classic 11 |
| 로봇 모델 | TurtleBot3 Waffle |
| 월드 | TurtleBot3 World |
| 자율주행 | Navigation2 (Nav2) |
| 위치 추정 | AMCL |
| 시각화 | RViz2 |
| 작업공간 | `~/turtlebot3_ws` |
| ROS_DOMAIN_ID | 30 (앞선 시뮬레이션 실습과 동일한 예시) |
| 지도 | `~/maps/sim_waffle/map.yaml` |
| 예상 소요 시간 | Navigation 약 30분 (설치 완료 기준), Fake Node 추가 실습 별도 |

> [!IMPORTANT]
> 모든 명령어는 Remote PC의 Ubuntu 로컬 터미널에서 실행합니다. 실제 TurtleBot3 또는 Raspberry Pi에 접속하여 실행하는 실습이 아닙니다. 실제 로봇과 시뮬레이션의 ROS Domain ID가 중복되지 않도록 합니다. 조별로 지정된 번호가 있다면 모든 터미널에 동일한 번호를 사용합니다.

## 1. Navigation의 개념 이해

### 1-1. SLAM과 Navigation의 차이

| 구분 | SLAM | Navigation |
| --- | --- | --- |
| 목적 | 로봇의 위치를 추정하면서 지도 생성 | 현재 위치에서 목표 위치까지 이동 |
| 지도 | 새로 생성하고 갱신 | 이전에 저장한 지도 사용 (이번 실습 기준) |
| 로봇 이동 | 키보드로 직접 이동하며 공간 탐색 | 목표점을 지정하면 자동 이동 |
| 주요 패키지 | Cartographer | Navigation2 (Nav2) |

이번 실습에서 Nav2는 이미 저장된 지도를 불러와 로봇의 위치를 추정하고, 목적지까지 이동할 경로를 계산합니다.

### 1-2. 자율주행의 동작 과정

예를 들어 건물 지도를 가지고 목적지까지 이동하는 경우, 먼저 지도에서 자신의 위치를 파악해야 합니다. 그다음 목적지까지 갈 수 있는 길을 선택하고, 이동 중 장애물을 만나면 피해 가야 합니다. 로봇도 이와 비슷한 과정을 수행합니다.

```text
저장한 지도(map.yaml, map.pgm) + LiDAR(/scan) + 이동 정보(/odom, /tf)
                                │
                                ▼
                    AMCL : 현재 위치 추정
                                │
목표 위치 (x, y, θ) ────────────┤
                                ▼
                    Nav2 : 경로 계획 및 제어
                                │
                                ▼
                    /cmd_vel : 속도 명령
                                │
                                ▼
                       Gazebo TurtleBot3 이동
```

| 구성 요소 | 역할 |
| --- | --- |
| Map Server | 저장된 지도를 ROS 2에서 사용할 수 있도록 제공 |
| AMCL | 지도, LiDAR 측정값과 로봇의 이동 정보를 이용하여 위치와 방향을 추정 |
| Global Planner | 현재 위치에서 목표 위치까지의 전체 경로 계산 |
| Controller | 경로를 따라 이동할 수 있도록 속도 명령 계산 |
| Costmap | 장애물 및 주변 통과 비용을 표현하여 안전한 이동에 활용 |
| `/cmd_vel` | 로봇의 직선 및 회전 속도 명령 |

> AMCL(Adaptive Monte Carlo Localization)은 여러 위치 후보를 확률적으로 평가해 로봇의 위치를 추정하는 알고리즘입니다. RViz2에서 위치 후보가 작은 화살표들의 집합으로 표시될 수 있습니다.

## 2. Navigation 실행 전 준비

### 2-1. ROS 2 환경 설정

`Ctrl + Alt + T`를 눌러 Ubuntu 터미널을 실행합니다.

```bash
source /opt/ros/humble/setup.bash
```

```bash
source ~/turtlebot3_ws/install/setup.bash
```

이미 `.bashrc`에 등록되어 있다면 생략할 수 있습니다. 이후 새 터미널에서도 ROS 2 환경과 작업공간이 불러와져 있어야 합니다.

### 2-2. 지도 파일 확인

SLAM에서 저장한 지도를 확인합니다.

```bash
ls -lh ~/maps/sim_waffle/map.yaml ~/maps/sim_waffle/map.pgm
```

두 파일이 모두 있어야 합니다. 지도가 없다면 위의 B단계을 먼저 진행합니다.

> 원본 교육자료처럼 홈 디렉터리에 `map.yaml`과 `map.pgm`을 저장했다면, Navigation 실행 명령의 지도 인자를 `map:=$HOME/map.yaml`로 변경합니다. 본 가이드는 앞 단계의 시뮬레이션 전용 경로를 기준으로 합니다.

### 2-3. 실행할 패키지 경로 확인하기 (선택)

다음 명령으로 ROS 2가 내 워크스페이스에서 빌드한 패키지를 사용하는지 확인할 수 있습니다.

```bash
ros2 pkg prefix turtlebot3_gazebo
ros2 pkg prefix turtlebot3_navigation2
ros2 pkg prefix turtlebot3_teleop
```

출력 경로가 내 홈 폴더의 `turtlebot3_ws/install/`로 이어지면 됩니다. 예를 들어 계정이 student라면 다음과 같이 표시됩니다.

```text
/home/student/turtlebot3_ws/install/turtlebot3_gazebo
/home/student/turtlebot3_ws/install/turtlebot3_navigation2
/home/student/turtlebot3_ws/install/turtlebot3_teleop
```

다른 경로가 나오면 2-1의 환경 설정을 순서대로 다시 실행하세요. 패키지가 계속 보이지 않으면 A-3에서 누락된 저장소만 내려받고 A-4에서 다시 빌드합니다.

### 터미널별 역할

| 창 | 실행할 프로그램 | 다음 단계로 넘어갈 때 |
| --- | --- | --- |
| 1번 | Gazebo | 가상 로봇이 나타나면 그대로 둡니다. |
| 2번 | Navigation2와 RViz2 | 지도가 보이면 현재 위치를 지정합니다. |
| 3번 | 키보드 조작 | 위치 보정 후 정지하고 목표 지정 전에 종료합니다. |

## 3. Gazebo 시뮬레이터 실행

**[Terminal 1 – Remote PC]**

> [!IMPORTANT]
> 이전 SLAM 실습의 Cartographer와 키보드 제어 노드를 각각 `Ctrl + C`로 종료합니다. 저장된 지도 기반 Navigation에서는 AMCL이 위치 추정을 담당하므로 Cartographer SLAM을 동시에 실행하지 않습니다. Gazebo는 동일한 월드를 사용한다면 유지해도 됩니다. 자동 장애물 회피 노드도 종료합니다.

### 3-1. 환경 변수 설정

```bash
source /opt/ros/humble/setup.bash
source ~/turtlebot3_ws/install/setup.bash
export ROS_DOMAIN_ID=30
```

```bash
export TURTLEBOT3_MODEL=waffle
```

### 3-2. TurtleBot3 World 실행

```bash
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
```

<p align="center">
  <img src="images/01_gazebo_world.png" alt="TurtleBot3 World에서 Waffle의 LiDAR가 주변 벽과 원통형 장애물을 감지하는 Gazebo 화면" width="750" />
</p>

Gazebo에서 로봇의 실제 시뮬레이션 위치와 바라보는 방향을 확인합니다. 이후 RViz2의 초기 위치 설정에 사용합니다.

> SLAM에서 지도를 만들 때 사용했던 것과 동일한 월드를 실행해야 합니다. 지도와 실제 시뮬레이션 환경이 다르면 올바른 위치 추정이 어려워집니다. Gazebo가 Pause 상태이면 Play로 전환합니다.

## 4. Navigation2 실행

**[Terminal 2 – Remote PC의 새 로컬 터미널]**

Terminal 1의 Gazebo를 유지한 상태에서 새로운 터미널을 실행합니다.

```bash
source /opt/ros/humble/setup.bash
source ~/turtlebot3_ws/install/setup.bash
export ROS_DOMAIN_ID=30
```

```bash
export TURTLEBOT3_MODEL=waffle
```

```bash
ros2 launch turtlebot3_navigation2 navigation2.launch.py use_sim_time:=True map:=$HOME/maps/sim_waffle/map.yaml
```

| 명령어 구성 | 의미 |
| --- | --- |
| `turtlebot3_navigation2` | TurtleBot3의 Navigation2 실행 패키지 |
| `navigation2.launch.py` | Navigation 및 RViz2 실행 설정 |
| `use_sim_time:=True` | Gazebo에서 사용하는 시뮬레이션 시간 |
| `map:=...` | 이전 SLAM에서 생성한 지도 YAML 파일 경로 |

<p align="center">
  <img src="images/02_navigation_start.png" alt="Gazebo와 저장된 지도가 표시된 RViz2 Navigation 실행 초기 화면" width="750" />
</p>

RViz2가 실행되고 이전 SLAM 단계에서 저장한 지도 형상이 나타나는지 확인합니다.

아직 로봇의 초기 위치를 올바르게 지정하지 않았다면 지도와 센서 데이터가 일치하지 않거나 Navigation이 준비되지 않은 상태일 수 있습니다.

## 5. 로봇 초기 위치 추정 (2D Pose Estimate)

**[RViz2 화면에서 진행]**

Navigation을 실행했다고 해서 로봇이 지도 위의 정확한 위치와 방향을 처음부터 알고 있는 것은 아닙니다. 따라서 Gazebo에 있는 로봇의 위치를 보고 RViz2에서 초기 위치를 지정합니다.

### 5-1. 초기 위치와 방향 지정

1. RViz2 상단의 **2D Pose Estimate** 버튼을 클릭합니다.
2. Gazebo 화면을 확인하여 로봇이 있는 곳과 대응하는 지도 위치를 찾습니다.
3. 지도에서 해당 위치를 마우스 왼쪽 버튼으로 클릭한 상태에서 로봇이 바라보는 방향으로 드래그합니다.
4. 마우스 버튼에서 손을 떼어 초기 위치를 설정합니다.

- 화살표의 시작점: 로봇의 현재 위치 `x`, `y`
- 화살표의 방향: 로봇의 현재 방향 `θ`

<p align="center">
  <img src="images/03_initial_pose_estimate.png" alt="초기 위치 지정 후 지도 하단에서 AMCL 위치 후보가 작은 녹색 화살표로 표시되는 RViz2 화면" width="750" />
</p>

위 사진의 작은 녹색 화살표들은 AMCL이 추정하는 여러 위치 후보(Particle)를 나타냅니다. 초기 위치가 정확하지 않다면 다시 **2D Pose Estimate**를 사용합니다.

### 5-2. 위치 추정 결과 확인

로봇의 LiDAR 측정점과 저장된 지도의 벽 및 장애물 위치가 일치하는지 확인합니다.

<p align="center">
  <img src="images/04_localization_costmap.png" alt="초기 위치 추정 이후 RViz2 지도 위에 장애물 주변 비용 지도와 로봇 위치가 표시된 모습" width="750" />
</p>

> [!NOTE]
> **2D Pose Estimate는 로봇을 이동시키거나 순간적으로 다른 장소로 옮기는 기능이 아닙니다.** 지도상에서 로봇이 현재 어디에 있는지 위치 추정 알고리즘에 알려주는 기능입니다.

## 6. 키보드로 이동하며 위치 추정 정확도 확인

**[Terminal 3 – Remote PC의 새 로컬 터미널]**

초기 위치를 지정한 후 로봇을 조금 움직이면 AMCL이 새로운 센서 정보를 활용하여 위치를 더 정확하게 추정할 수 있습니다.

```bash
source /opt/ros/humble/setup.bash
source ~/turtlebot3_ws/install/setup.bash
export ROS_DOMAIN_ID=30
```

```bash
export TURTLEBOT3_MODEL=waffle
```

```bash
ros2 run turtlebot3_teleop teleop_keyboard
```

```text
      w
  a   s   d
      x
```

| 키 | 기능 |
| --- | --- |
| `w` | 선속도 증가 (전진 방향) |
| `x` | 선속도 감소 (후진 방향) |
| `a` | 각속도 증가 (좌회전 방향) |
| `d` | 각속도 감소 (우회전 방향) |
| `s` 또는 Space | 정지 |

1. 장애물과 충돌하지 않도록 저속으로 조금씩 전진하거나 회전합니다.
2. RViz2에서 센서 측정점이 지도와 정렬되는지 관찰합니다.
3. 위치 후보 화살표가 로봇 주변으로 집중되는지 확인합니다.
4. `s` 또는 Space로 정지한 뒤 `Ctrl + C`로 키보드 제어 노드를 종료합니다.

<p align="center">
  <img src="images/05_teleop_localization.png" alt="키보드로 가상 로봇을 움직이며 Gazebo 위치와 RViz2의 위치 추정 결과를 비교하는 모습" width="750" />
</p>

> [!WARNING]
> 자율주행을 시작하기 전에 반드시 키보드 제어 노드를 종료합니다. Teleoperation과 Navigation2가 동시에 속도 명령을 발행하면 로봇의 동작이 불안정할 수 있습니다.

## 7. 목표 위치 지정 및 자율주행

**[RViz2 화면에서 진행]**

### 7-1. Navigation2 Goal 지정

1. RViz2 상단의 **Navigation2 Goal** 버튼을 클릭합니다. (환경에 따라 `Nav2 Goal`로 표시될 수 있습니다.)
2. 지도에서 이동하고 싶은 장애물이 없는 위치를 선택합니다.
3. 마우스 왼쪽 버튼을 누른 상태로 목적지에서 로봇이 바라볼 방향을 드래그합니다.
4. 마우스 버튼에서 손을 떼면 자율주행이 시작됩니다.

이때 지정하는 목표는 로봇의 위치와 방향을 포함하는 Pose입니다.

| 항목 | 의미 |
| --- | --- |
| `x` | 지도상 목표의 X 좌표 (m) |
| `y` | 지도상 목표의 Y 좌표 (m) |
| `θ` | 도착 후 바라볼 방향 (yaw, 회전각) |

처음에는 로봇과 가까운 자유 공간을 목표로 설정하고, 성공하면 더 먼 위치를 선택합니다.

> [!TIP]
> 지도에서 마우스 휠로 확대·축소하여 목표를 정확하게 설정할 수 있습니다. 벽, 장애물 내부 또는 통과하기 어려운 좁은 공간은 목표 위치로 선택하지 않습니다.

### 7-2. 경로 생성 확인

<p align="center">
  <img src="images/06_navigation_path.png" alt="목표 지정 후 RViz2에 확대된 비용 지도, 로봇 위치 및 이동 경로가 표시된 화면" width="750" />
</p>

목표를 지정하면 Nav2는 현재 위치에서 목표 위치까지 갈 수 있는 경로를 계산합니다. 학생들은 RViz2에서 경로와 로봇의 이동 방향을 확인합니다.

- **Global Path(전역 경로)**: 목표점까지 이동하기 위해 계획한 전체 경로
- **Local Path(지역 경로)**: 로봇 주변 상황을 고려한 가까운 구간의 주행 경로 또는 제어 계획 (사용하는 Controller에 따라 표시 방식이 달라짐)

### 7-3. 자율주행 결과 확인

<p align="center">
  <img src="images/07_navigation_movement.png" alt="Gazebo의 Waffle이 목표 방향으로 이동하는 동안 RViz2에서 주행 상태를 확인하는 화면" width="750" />
</p>

1. Gazebo에서 로봇이 자동으로 이동하는지 확인합니다.
2. RViz2에서 지도상의 로봇 위치와 이동 경로를 관찰합니다.
3. 로봇이 장애물 주변을 피해 이동하는지 확인합니다.
4. 목표 위치에 도착하여 지정된 방향으로 정렬하는지 확인합니다.

RViz2의 Navigation2 패널에서 주행 상태를 확인합니다. 주행을 중단할 경우 활성화된 **Cancel** 버튼으로 목표를 취소합니다.

### 7-4. 2D Pose Estimate와 Navigation2 Goal의 차이

| 기능 | 2D Pose Estimate | Navigation2 Goal |
| --- | --- | --- |
| 의미 | 로봇이 현재 어디에 있는지 설정 | 로봇이 앞으로 어디로 이동할지 설정 |
| 지정 정보 | 현재 위치와 방향 | 목표 위치와 방향 |
| 실행 결과 | 위치 추정 초기화 | 경로 계획 및 자율주행 |
| 학습 순서 | 먼저 실행 | 위치 추정이 정상인 상태에서 실행 |

## 8. Costmap(비용 지도) 이해

SLAM 단계에서 생성한 지도에는 벽과 장애물이 있는 공간, 이동 가능한 공간, 미확인 공간이 표현되어 있습니다. 그러나 로봇은 크기가 있으므로 장애물 바로 옆을 지나가면 충돌할 수 있습니다.

Navigation2에서는 장애물뿐 아니라 주변에 접근할 때의 위험 또는 이동 비용을 표현하는 **Costmap**을 이용합니다.

| 구분 | 역할 |
| --- | --- |
| Static Map | SLAM에서 저장한 환경의 지도 |
| Global Costmap | 넓은 범위의 경로 계획에 사용되는 비용 지도 |
| Local Costmap | 로봇 주변의 장애물 정보와 제어에 사용되는 비용 지도 |
| Inflation Layer | 장애물 주변에 비용을 부여하여 여유 공간 확보에 도움 |

원본 RViz2 사진에서 벽과 원형 장애물 주변에 청록색·분홍색 등의 영역이 나타납니다. 전체 색상과 의미는 RViz2의 Costmap 표시 설정과 레이어에 따라 달라질 수 있으며, 일반적으로 장애물 및 주변의 이동 비용을 시각화합니다.

> Costmap에서 비용이 높은 영역은 가능한 한 피하는 경로를 계획합니다. 모든 색상이 장애물 그 자체를 의미하지는 않으며, 모든 색상 영역이 무조건 진입 불가능한 것도 아닙니다.

### 학생 실습 미션

| 미션 | 관찰할 내용 |
| --- | --- |
| 가까운 목표 지정 | 로봇이 직접 조작 없이 목표로 이동하는가? |
| 장애물 반대편 목표 지정 | 장애물을 피하는 경로가 생성되는가? |
| 같은 위치에 다른 방향 지정 | 로봇이 목표에 도착해서 지정한 방향으로 회전하는가? |
| 장애물 근처 목표 선택 | 목표 위치의 이동 가능성에 따라 계획이 어떻게 달라지는가? |
| 주행 중 목표 취소 | 로봇이 자율주행을 중단하는가? |

## 9. Navigation 오류 해결

| 증상 | 확인할 내용 |
| --- | --- |
| Navigation 패키지를 찾을 수 없음 | 2단계의 의존성 설치, 빌드 및 source 확인 |
| RViz2에 지도가 표시되지 않음 | YAML 경로, YAML의 image 항목, PGM 존재 여부 확인 |
| 로봇 위치와 지도 센서 정보가 다름 | 초기 위치와 방향 재설정, 동일 월드인지 확인 |
| Navigation 또는 Localization이 활성화되지 않음 | Gazebo 실행/Play 상태, Domain ID, 초기 위치, 터미널 오류 확인 |
| 목표 버튼이 없거나 오류 발생 | TurtleBot3 Navigation2 launch로 RViz2를 실행했는지, Nav2 RViz 플러그인 및 패키지 설치 확인 |
| 경로가 생성되지 않음 | 목표점이 자유 공간에 있는지, Costmap과 초기 위치 추정이 정상인지 확인 |
| 로봇이 움직이지 않거나 불안정함 | 기존 키보드 제어/장애물 회피 노드 종료, `/cmd_vel`, Gazebo Play 상태 확인 |

필요한 경우 새 터미널에서 동일한 Domain ID를 설정하고 확인합니다.

```bash
source /opt/ros/humble/setup.bash
source ~/turtlebot3_ws/install/setup.bash
export ROS_DOMAIN_ID=30
```

```bash
ros2 topic list
```

```bash
ros2 topic info /map
```

```bash
ros2 topic info /scan
```

```bash
ros2 topic info /cmd_vel
```

```bash
ros2 action list
```

`/navigate_to_pose`는 Nav2의 목표 위치 주행에 사용되는 Action입니다. Action 목록에 표시되는지 확인합니다.

## 10. Navigation 실습 종료

| 터미널 | 실행 내용 | 종료 |
| --- | --- | --- |
| Terminal 1 | Gazebo TurtleBot3 World | 마지막에 종료 |
| Terminal 2 | Navigation2 및 RViz2 | 목표 취소 후 종료 |
| Terminal 3 | 키보드 제어 (위치 보정용) | 목표 지정 전에 종료 |

1. 자율주행 중이라면 RViz2에서 목표를 취소하고 로봇이 정지하는지 확인합니다.
2. Terminal 2에서 `Ctrl + C`를 눌러 Navigation2를 종료합니다.
3. Terminal 1에서 `Ctrl + C`를 눌러 Gazebo를 종료합니다.

---

## 11. 추가 실습 – Fake Node Simulation

Fake Node는 Gazebo 물리 엔진 없이 RViz2에서 단순화된 가상 TurtleBot3 모델의 움직임을 확인할 수 있는 시뮬레이션 방식입니다.

> 이 실습은 Navigation 자율주행을 진행하는 과정과 별개입니다. Gazebo, SLAM, Navigation 및 기존 Teleoperation을 모두 종료한 상태에서 시작합니다.

### 11-1. Gazebo와 Fake Node의 차이

| 항목 | Gazebo | Fake Node |
| --- | --- | --- |
| 물리 엔진 | 사용 | 사용하지 않음 |
| LiDAR 등의 가상 센서 | 지원 | 기본적으로 지원하지 않음 |
| 장애물과 충돌 등 물리 현상 | 시뮬레이션 가능 | 물리적 검증 불가 |
| 로봇 모델 및 속도 명령 테스트 | 가능 | 가능 |
| SLAM 및 실제적인 Navigation 검증 | 가능 | 적합하지 않음 |

### 11-2. Fake Node 실행

설치 경로를 확인하려면 아래 환경 설정을 적용한 뒤 실행 명령 전에 `ros2 pkg prefix turtlebot3_fake_node`를 입력합니다. 패키지가 없으면 A-3의 `turtlebot3_simulations` 저장소와 A-4의 빌드 결과를 확인하세요.

**[Terminal 1 – Remote PC]**

```bash
source /opt/ros/humble/setup.bash
source ~/turtlebot3_ws/install/setup.bash
export ROS_DOMAIN_ID=30
```

```bash
export TURTLEBOT3_MODEL=waffle
```

```bash
ros2 launch turtlebot3_fake_node turtlebot3_fake_node.launch.py
```

<p align="center">
  <img src="images/08_fake_node_rviz.png" alt="Gazebo 없이 RViz2에 표시된 가상 TurtleBot3 모델 및 Odometry 시각화 화면" width="750" />
</p>

RViz2에서 가상 로봇 모델과 좌표계를 확인합니다. Gazebo 창은 실행되지 않습니다.

### 11-3. 키보드 제어

**[Terminal 2 – Remote PC의 새 로컬 터미널]**

```bash
source /opt/ros/humble/setup.bash
source ~/turtlebot3_ws/install/setup.bash
export ROS_DOMAIN_ID=30
```

```bash
export TURTLEBOT3_MODEL=waffle
```

```bash
ros2 run turtlebot3_teleop teleop_keyboard
```

<p align="center">
  <img src="images/09_fake_node_movement.png" alt="키보드 속도 명령에 따라 RViz2에서 이동하는 Fake Node 로봇과 빨간 Odometry 화살표 표시" width="750" />
</p>

`w`, `x`, `a`, `d` 키를 눌러 로봇 모델의 이동과 회전을 확인합니다. `s` 또는 Space로 정지합니다.

사진의 빨간 화살표는 Odometry 표시 설정에 따른 로봇의 위치 및 방향 정보입니다. LiDAR 측정점이나 AMCL 위치 후보가 아닙니다.

### 11-4. 관찰 및 종료

- 키보드 명령에 따라 RViz2의 로봇 모델이 이동하는지 확인합니다.
- 로봇이 회전할 때 방향 및 Odometry 표시가 변화하는지 확인합니다.
- Gazebo 실습과 달리 실제적인 물리 충돌이나 LiDAR 환경 관측을 확인하는 실습이 아니라는 점을 이해합니다.
- Terminal 2에서 정지 키를 누른 후 `Ctrl + C`로 키보드 제어를 종료하고, Terminal 1의 Fake Node를 `Ctrl + C`로 종료합니다.

## 12. 실습 완료 및 학습 확인

- [ ] 이전 SLAM에서 저장한 지도 불러오기
- [ ] Gazebo 및 Navigation2 정상 실행
- [ ] 2D Pose Estimate로 위치와 방향 설정
- [ ] 키보드 이동을 통한 위치 추정 확인 및 Teleoperation 종료
- [ ] Navigation2 Goal로 목표 위치와 방향 설정
- [ ] 자율주행 및 장애물 회피 경로 관찰
- [ ] Global Path와 Costmap의 역할 이해
- [ ] Fake Node와 Gazebo의 차이 이해 (추가 실습)

### 생각해 보기

1. SLAM에서 만들어진 지도가 Navigation에 필요한 이유는 무엇인가요?
2. 2D Pose Estimate와 Navigation2 Goal의 차이는 무엇인가요?
3. AMCL의 위치 후보가 여러 개인 이유는 무엇인가요?
4. 지도에서 장애물 주변까지 Costmap 비용을 부여하는 이유는 무엇인가요?
5. Gazebo와 Fake Node 중 LiDAR를 이용한 SLAM 실습에 적합한 방식은 무엇인가요?

## 참고 자료

- [ROBOTIS – Navigation Simulation](https://emanual.robotis.com/docs/en/platform/turtlebot3/nav_simulation/)
- [ROBOTIS – Fake Node Simulation](https://emanual.robotis.com/docs/en/platform/turtlebot3/fakenode_simulation/)
- [ROBOTIS – Simulation](https://emanual.robotis.com/docs/en/platform/turtlebot3/simulation/)
- [Navigation2 공식 문서](https://docs.nav2.org/)
- [TurtleBot3 GitHub – Humble](https://github.com/ROBOTIS-GIT/turtlebot3/tree/humble)

---

**FuelLogic | 퓰로직**
