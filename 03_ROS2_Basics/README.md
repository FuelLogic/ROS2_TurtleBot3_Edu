# ROS 2 첫 실습 | turtlesim으로 도구 사용법 익히기

**실습 환경** Ubuntu 22.04 Desktop · ROS 2 Humble · Bash  
**준비물** ROS 2 Humble이 설치된 노트북 한 대. 실제 로봇이나 Gazebo는 필요하지 않습니다.

오늘은 거북이 한 마리를 움직이면서 **어떤 프로그램이 실행 중인지, 누가 명령을 보내는지, 실제로 어떤 값이 오가는지** 확인합니다. 거북이는 도구를 연습하기 위한 화면입니다.

| 궁금한 점 | 사용할 도구 |
|---|---|
| 설치한 패키지에서 어떤 프로그램을 실행할 수 있을까? | ros2 pkg, ros2 run |
| 지금 어떤 프로그램이 연결되어 있을까? | ros2 node, rqt_graph |
| 거북이에게 어떤 값이 전달될까? | ros2 topic, ros2 interface |
| 위치가 얼마나 자주 바뀌고 숫자로는 어떻게 보일까? | ros2 topic hz, rqt_plot |
| 화면에 남은 선을 어떻게 지울까? | ros2 service, rqt Service Caller |
| 거북이 창의 배경 설정은 어디서 바꿀까? | ros2 param |

## 1. 터미널 세 개 준비하기

Ctrl + Alt + T로 터미널 세 개를 열고 나란히 배치합니다. 아래 번호는 창을 구분하기 위한 표시입니다. 명령어 앞에 입력하지 마세요.

| 창 | 역할 | 실습 중 상태 |
|---|---|---|
| 1번 | 거북이 화면 실행 | 마지막까지 실행 유지 |
| 2번 | 키보드 조작 | 방향키를 누르기 전에 이 창을 클릭 |
| 3번 | 목록 조회, 메시지 관찰, 도구 실행 | 한 도구를 끝낸 뒤 다음 명령 실행 |

**세 창에서 각각** 다음 명령을 한 줄씩 실행합니다.

~~~bash
source /opt/ros/humble/setup.bash
echo "$ROS_DISTRO"
echo "$ROS_DOMAIN_ID"
~~~

첫 번째 출력은 humble입니다. 마지막 값은 세 창이 같아야 합니다. 모두 비어 있으면 기본 통신 그룹을 사용합니다. 교실에서 다른 학생의 거북이까지 움직이지 않도록 강사가 지정한 번호를 사용하세요. 예를 들어 31번이면 프로그램을 실행하기 전에 세 창에서 각각 다음 명령을 입력합니다.

~~~bash
export ROS_DOMAIN_ID=31
~~~

> **터미널 사용 팁**  
> Ctrl + Shift + V로 붙여넣고 Enter로 실행합니다. 위쪽 화살표는 방금 쓴 명령을 불러옵니다. 출력이 계속 이어질 때는 **그 창에서만 Ctrl + C**를 눌러 끝냅니다.

## 2. ros2 pkg로 설치 여부 확인하기

**3번 터미널**에서 실행합니다.

~~~bash
ros2 pkg executables turtlesim
~~~

목록에서 아래 두 줄을 찾습니다. 다른 항목이 더 있어도 정상입니다.

~~~text
turtlesim turtlesim_node
turtlesim turtle_teleop_key
~~~

앞쪽은 프로그램을 묶어 둔 **패키지 이름**, 뒤쪽은 그 안에서 실행할 **프로그램 이름**입니다.

turtlesim이나 rqt 도구가 없는 경우에만 아래 명령으로 설치합니다. 설치 권한이 없으면 강사에게 요청하세요.

~~~bash
sudo apt update
sudo apt install ros-humble-turtlesim ros-humble-rqt ros-humble-rqt-common-plugins
~~~

## 3. ros2 run으로 프로그램 두 개 실행하기

### 1번 터미널에서 거북이 창 열기

~~~bash
ros2 run turtlesim turtlesim_node
~~~

파란 창 가운데 거북이가 보이면 성공입니다. 1번 터미널에 다음 명령을 입력할 자리가 안 보여도 정상입니다. 프로그램이 실행 중이므로 그대로 둡니다.

### 2번 터미널에서 키보드 연결하기

~~~bash
ros2 run turtlesim turtle_teleop_key
~~~

**2번 터미널을 클릭하고** 위쪽 방향키를 한 번 누릅니다. 거북이가 앞으로 움직이며 선을 남기는지 봅니다.

| 키 | 동작 |
|---|---|
| ↑ / ↓ | 전진 / 후진 |
| ← / → | 왼쪽 / 오른쪽 회전 |

한 번 누르면 잠깐 움직이고 멈춥니다. 거북이 창은 움직임을 보는 곳이고, 키 입력을 받는 곳은 2번 터미널입니다.

## 4. ros2 node로 실행 중인 노드 찾기

**3번 터미널**에서 목록을 확인한 뒤 한 노드를 자세히 살펴봅니다.

~~~bash
ros2 node list
ros2 node info /turtlesim
~~~

- **list**는 실행 중인 노드의 이름을 보여 줍니다. /turtlesim과 /teleop_turtle을 찾으세요.
- **info**는 특정 노드의 연결 정보를 보여 줍니다. 아래 두 항목을 찾으세요.

| /turtlesim의 출력 항목 | 찾을 이름 | 의미 |
|---|---|---|
| Subscribers | /turtle1/cmd_vel | 거북이가 속도 명령을 받습니다. |
| Publishers | /turtle1/pose | 거북이가 현재 위치와 방향을 보냅니다. |

실행한 프로그램 이름은 turtlesim_node이고, 실행 후 목록에 표시되는 노드 이름은 /turtlesim입니다. **info에는 list에서 확인한 이름**을 넣습니다.

## 5. rqt_graph로 연결 관계 읽기

**3번 터미널**에서 실행합니다.

~~~bash
rqt_graph
~~~

1. 왼쪽 위의 보기 목록에서 **Nodes/Topics (active)**를 선택합니다. 버전에 따라 비슷한 이름으로 표시됩니다.
2. 새로고침 버튼을 클릭합니다. 마우스를 버튼에 잠시 올리면 기능 이름이 보입니다.
3. /teleop_turtle을 찾고, 화살표를 따라 /turtle1/cmd_vel과 /turtlesim을 찾습니다.
4. 토픽 이름이 생략되면 **Nodes/Topics (all)**로 바꿔 다시 확인합니다.

~~~text
/teleop_turtle  ──▶  /turtle1/cmd_vel  ──▶  /turtlesim
  키 입력 노드          속도 명령 토픽          거북이 노드
~~~

**읽는 방법** 왼쪽 노드가 명령을 발행하고 오른쪽 노드가 구독합니다. 토픽은 두 노드가 데이터를 주고받는 통로입니다.

그래프 창을 닫습니다. 3번 터미널에 입력 자리가 돌아오지 않으면 해당 창에서 Ctrl + C를 누릅니다.

## 6. ros2 topic으로 방향키가 보낸 값 확인하기

### 목록과 메시지 형식 찾기

**3번 터미널**에서 실행합니다.

~~~bash
ros2 topic list -t
ros2 topic info /turtle1/cmd_vel
ros2 interface show geometry_msgs/msg/Twist
~~~

첫 명령은 토픽 이름과 데이터 형식을 함께 보여 줍니다. 두 번째 명령에서 Type이 geometry_msgs/msg/Twist인지 확인합니다. 세 번째 명령은 이 메시지에 어떤 칸이 있는지 보여 줍니다.

### 실제 값 관찰하기

**3번**에서 아래 명령을 실행합니다.

~~~bash
ros2 topic echo /turtle1/cmd_vel
~~~

출력이 없어도 기다리세요. 이제 **2번**을 클릭해 ↑를 한 번 누르고, 잠시 뒤 ←를 한 번 누릅니다. **3번**에서 각 입력 직후의 출력을 비교합니다.

| 누른 키 | 확인할 항목 | 읽는 방법 |
|---|---|---|
| ↑ | linear 아래 x | 전진 명령이므로 양수 |
| ↓ | linear 아래 x | 후진 명령이므로 음수 |
| ← | angular 아래 z | 반시계 방향 회전이므로 양수 |
| → | angular 아래 z | 시계 방향 회전이므로 음수 |

관찰을 마치면 **3번에서 Ctrl + C**를 누릅니다. 1번과 2번은 계속 실행합니다.

## 7. 거북이의 위치와 발행 주기 확인하기

**3번 터미널**에서 한 번만 읽는 옵션을 사용합니다.

~~~bash
ros2 topic echo /turtle1/pose --once
~~~

x와 y는 화면 속 위치, theta는 거북이가 바라보는 각도입니다. 2번에서 거북이를 조금 움직인 뒤 3번에서 위쪽 화살표와 Enter로 같은 명령을 다시 실행하세요.

다음 명령은 위치 정보가 1초에 몇 번 도착하는지 측정합니다.

~~~bash
ros2 topic hz /turtle1/pose
~~~

average rate가 나오면 값을 읽습니다. 예를 들어 60 Hz라면 초당 평균 60회 메시지를 받는다는 뜻입니다. 측정값은 PC 환경에 따라 다릅니다. **Ctrl + C**로 끝냅니다.

> **구분하기**  
> /turtle1/cmd_vel은 거북이에게 보낸 명령입니다. /turtle1/pose는 거북이의 상태입니다. 거북이가 멈춰 있어도 같은 위치가 반복해서 전달될 수 있습니다.

## 8. rqt_plot으로 위치 변화 그리기

**3번 터미널**에서 다음과 같이 실행합니다.

~~~bash
rqt_plot /turtle1/pose/x /turtle1/pose/y
~~~

1. 그래프 범례에서 x와 y에 해당하는 선을 찾습니다.
2. 선이 없다면 위쪽 Topic 입력란에 **/turtle1/pose/x**를 입력하고 **+** 버튼을 누릅니다. y도 같은 방법으로 추가합니다.
3. 2번 창에서 ↑를 누르고 그래프를 봅니다. 거북이가 오른쪽을 보고 있다면 주로 x가 증가합니다.
4. 거북이가 멈추면 두 선이 수평으로 이어지는지 확인합니다.

가로축은 시간, 세로축은 선택한 좌표값입니다. 화면 속 이동 경로와 시간에 따른 좌표 그래프는 모양이 다를 수 있습니다. 확인 후 그래프 창을 닫습니다.

## 9. ros2 service와 rqt로 선 지우기

### 터미널에서 서비스 호출하기

**3번 터미널**에서 실행합니다.

~~~bash
ros2 service list -t
ros2 service type /clear
ros2 service call /clear std_srvs/srv/Empty "{}"
~~~

/clear는 거북이의 위치를 그대로 두고 지나온 선을 지웁니다. 빈 중괄호는 따로 입력할 요청값이 없다는 뜻입니다.

### 같은 작업을 마우스로 해 보기

2번에서 ↑를 눌러 새 선을 만든 뒤 3번에서 실행합니다.

~~~bash
rqt
~~~

1. 위쪽 메뉴에서 **Plugins → Services → Service Caller**를 선택합니다.
2. Service 목록에서 **/clear**를 선택합니다. 목록이 비었다면 새로고침합니다.
3. **Call**을 한 번 클릭합니다.
4. 거북이는 같은 자리에 남고 선만 사라졌는지 확인합니다.

터미널의 service call과 화면의 Call 버튼은 같은 서비스를 요청합니다. 창을 닫고 3번으로 돌아옵니다.

## 10. ros2 param으로 배경 설정 읽고 바꾸기

파라미터는 노드가 사용하는 설정값입니다. **3번 터미널**에서 먼저 목록을 보고 원래 값을 기록합니다.

~~~bash
ros2 param list /turtlesim
ros2 param get /turtlesim background_r
~~~

빨간색 성분을 200으로 바꾼 뒤 값을 다시 읽습니다.

~~~bash
ros2 param set /turtlesim background_r 200
ros2 param get /turtlesim background_r
~~~

배경색이 바로 바뀌지 않으면 /clear를 한 번 호출하세요. 다음 명령의 69는 기본 설정 예시입니다. 처음 기록한 값이 다르면 그 숫자로 바꿔 실행합니다.

~~~bash
ros2 param set /turtlesim background_r 69
ros2 service call /clear std_srvs/srv/Empty "{}"
~~~

## 11. 도구가 제대로 작동하지 않을 때

| 증상 | 먼저 확인할 것 |
|---|---|
| ros2 명령을 찾을 수 없음 | 해당 창에서 source /opt/ros/humble/setup.bash를 다시 실행합니다. |
| 방향키를 눌러도 반응이 없음 | 2번 터미널을 클릭했는지, 키보드 조작 프로그램이 실행 중인지 확인합니다. |
| 노드나 토픽이 보이지 않음 | 1번과 2번이 실행 중인지 확인합니다. 세 창의 ROS_DOMAIN_ID가 다르면 맞춘 뒤 프로그램을 다시 시작합니다. |
| cmd_vel 출력이 비어 있음 | echo가 실행 중인 상태에서 2번 창을 클릭하고 방향키를 누릅니다. |
| rqt 메뉴에 도구가 없음 | rqt를 닫고 rqt --force-discover를 실행합니다. 공통 플러그인 설치 여부도 확인합니다. |
| 긴 명령을 잊어버림 | ros2 topic --help 또는 ros2 topic echo --help로 사용 가능한 옵션을 봅니다. |

## 12. 종료하면서 노드 목록 다시 보기

1. 3번에서 그래프나 관찰 명령을 종료합니다.
2. 2번에서 Ctrl + C를 눌러 키보드 조작을 종료합니다.
3. 3번에서 ros2 node list를 실행해 /teleop_turtle이 사라졌는지 확인합니다.
4. 1번에서 Ctrl + C를 눌러 거북이 창을 닫습니다.
5. 잠시 뒤 3번에서 ros2 node list를 다시 실행해 /turtlesim도 사라졌는지 확인합니다.

### 도구 선택 요약

| 하고 싶은 일 | 사용할 명령 |
|---|---|
| 프로그램 실행 | ros2 run |
| 목록 확인과 상세 조회 | ros2 node list, ros2 node info |
| 연결 관계 보기 | rqt_graph |
| 데이터 구조 확인 | ros2 interface show |
| 실제 메시지와 수신 주기 확인 | ros2 topic echo, ros2 topic hz |
| 숫자의 변화를 그래프로 보기 | rqt_plot |
| 동작 한 번 요청하기 | ros2 service call, rqt Service Caller |
| 설정 확인과 변경 | ros2 param get, ros2 param set |

### 참고 자료

- [ROS 2 Humble 공식 자료 · turtlesim과 rqt 시작하기](https://docs.ros.org/en/humble/Tutorials/Beginner-CLI-Tools/Introducing-Turtlesim/Introducing-Turtlesim.html)
- [ROS 2 Humble 공식 자료 · 토픽과 연결 관계](https://docs.ros.org/en/humble/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Topics/Understanding-ROS2-Topics.html)
