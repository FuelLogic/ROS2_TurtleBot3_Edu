# Linux와 Ubuntu로 시작하는 로봇 실습

구미마이스터고 · Fuel Logic · PART 02

Ubuntu 22.04 LTS와 Bash를 기준으로 합니다. 명령은 한 줄씩 입력하고 Enter를 누르세요. ROS 2와 로봇이 없는 경우 17~21쪽은 설명을 읽고 22쪽부터 노트북으로 진행해도 됩니다.

## 2. 실습 안내

3–6쪽은 운영체제, 7–13쪽은 터미널과 파일, 14–18쪽은 개발 환경, 19–21쪽은 로봇 연결, 22–26쪽은 Python 실습과 복습입니다.

## 3. 로봇에서 운영체제는 어떤 일을 할까요?

**운영체제의 역할**

로봇이 카메라 영상을 받는 동안에도 바퀴 제어 프로그램은 계속 작동합니다. 운영체제는 여러 프로그램이 CPU와 메모리를 나누어 쓰도록 관리합니다. 파일을 저장하거나 USB 장치와 통신할 때도 운영체제의 도움을 받습니다.

## 4. Linux와 Ubuntu는 어떤 관계일까요?

Linux 커널은 프로그램이 CPU와 메모리, 장치를 사용할 수 있도록 관리합니다.

Ubuntu는 Linux 커널에 설치 도구와 기본 프로그램을 함께 담은 배포판입니다.

Debian과 Fedora도 Linux 커널을 사용하는 배포판입니다. Linux의 펭귄 마스코트는 턱스입니다.

## 5. 노트북과 로봇에서 Ubuntu 화면이 다른 이유

**노트북의 Ubuntu Desktop**  
화면에서 앱을 열고 마우스로 조작합니다. Gazebo와 RViz로 로봇과 지도를 확인합니다.

**로봇의 Ubuntu Server**  
기본 설치에서는 주로 터미널을 사용합니다. 노트북에서 SSH로 접속해 명령을 실행합니다.

## 6. 실습에서 Ubuntu 22.04를 쓰는 이유

**ROS 2 Humble과의 호환성**

22.04는 2022년 4월에 출시했다는 뜻입니다. LTS는 장기 지원을 뜻합니다. 이번 수업에서는 Ubuntu 22.04에 맞춘 ROS 2 Humble 패키지를 사용합니다. 설치 전에는 운영체제 버전과 로봇의 드라이버 지원 여부를 확인합니다.

## 7. 터미널에서 첫 명령 실행하기

**창 열기**  
Ubuntu Desktop에서 Ctrl + Alt + T를 누릅니다. 터미널은 명령과 결과를 보여 주는 창입니다. Bash는 명령을 해석하는 셸입니다.

**첫 명령**  
whoami를 입력하고 Enter를 누릅니다. 현재 로그인한 계정 이름이 출력됩니다. 대소문자와 띄어쓰기를 구분하세요.

**화면 읽기**  
student@laptop:~$ 에서 student는 계정이고 laptop은 기기 이름입니다. ~는 홈 폴더입니다. 명령을 따라 할 때 앞에 표시된 $는 입력하지 않습니다.

## 8. 터미널에서 자주 쓰는 단축키

**복사와 붙여넣기**  
Ctrl + Shift + C로 복사하고 Ctrl + Shift + V로 붙여넣습니다. 명령을 실행하기 전에 붙여넣은 내용을 확인하세요.

**입력 줄이기**  
Tab으로 파일 이름을 완성하고 위쪽 화살표로 이전 명령을 불러옵니다. 후보가 여러 개라면 Tab을 두 번 눌러 목록을 확인합니다.

**실행 중단**  
Ctrl + C로 현재 실행 중인 프로그램에 중단을 요청합니다. 예를 들어 계속 실행되는 ping을 끝내고 다시 명령을 입력할 수 있습니다.

## 9. 내가 지금 어느 폴더에 있는지 확인하기

**노트북 터미널**  
홈 폴더에서 출발해 한 단계 위로 올라갔다가 다시 돌아옵니다.

~~~bash
cd ~
pwd
ls -a
cd ..
pwd
cd ~
~~~

pwd는 현재 경로를 보여 줍니다. ls -a는 숨김 파일까지 표시하고 cd .. 은 상위 폴더로 이동합니다.

예를 들어 /home/student에서 cd .. 을 실행하면 /home으로 이동합니다. /로 시작하면 절대 경로이고, 현재 폴더에서 출발하는 경로는 상대 경로입니다.

## 10. 실습 1  파일을 만들고 복사한 뒤 이름 바꾸기

**노트북 터미널**  
처음 만드는 연습 폴더에서 실행합니다. 같은 이름의 폴더가 이미 있다면 새 이름을 쓰세요.

~~~bash
mkdir ~/robot_test
cd ~/robot_test
touch test.txt
cp test.txt copy.txt
mv copy.txt robot.txt
ls -l
~~~

test.txt와 robot.txt가 남아 있으면 성공입니다. copy.txt는 robot.txt로 이름이 바뀌었습니다.

mkdir는 폴더를 만들고 touch는 없는 파일을 새로 만듭니다. cp는 원본을 남기고 복사하며 mv는 이름이나 위치를 바꿉니다. 이미 있는 파일을 덮어쓰지 않도록 확인하세요.

## 11. 실습 2  nano에서 첫 문장 쓰기

**노트북 터미널**

~~~bash
nano robot.txt
~~~
  
편집기가 열리면 아래 두 줄을 파일 내용으로 입력하세요.

~~~text
FuelLogic ROS 2 Education
Hello Robot!
~~~

Ctrl + O를 누르고 Enter로 파일명을 확인합니다. Ctrl + X를 누르면 터미널로 돌아옵니다.

연습 폴더를 새로 열었다면 먼저 cd ~/robot_test를 실행합니다. nano 화면 아래의 ^O는 Ctrl + O를 뜻합니다.

## 12. 저장한 파일에서 원하는 단어 찾기

**노트북 터미널   robot_test 폴더**  
파일 전체를 읽은 뒤 Robot이 들어간 줄을 찾아봅니다.

~~~bash
cat robot.txt
grep "Robot" robot.txt
head -n 1 robot.txt
tail -n 1 robot.txt
~~~

grep 결과는 Hello Robot! 입니다. head는 첫 줄을, tail은 마지막 줄을 보여 줍니다.

grep은 기본적으로 대소문자를 구분합니다. grep -i "robot" robot.txt로 두 표기를 함께 찾을 수 있습니다.

## 13. 파일을 찾지 못했을 때 확인하는 순서

**현재 경로**  
pwd로 현재 폴더를 확인합니다. 다른 폴더라면 cd ~/robot_test로 돌아갑니다.

**정확한 파일명**  
ls -l로 파일 이름과 권한을 확인합니다. Linux에서 Robot.txt와 robot.txt는 서로 다른 파일입니다.

**삭제 전 확인**  
rm은 파일을 삭제하고 rmdir은 빈 폴더를 삭제합니다. 터미널에서 삭제한 파일은 보통 휴지통에 남지 않습니다. 실습 파일은 보관하세요.

## 14. 설치 전에 Ubuntu 버전과 CPU 확인하기

**노트북 또는 라즈베리파이**  
같은 명령을 노트북과 로봇에서 실행하고 결과를 비교합니다.

~~~bash
lsb_release -d
uname -m
free -h
df -h /
~~~

첫 줄은 Ubuntu 버전, 둘째 줄은 CPU 구조입니다. 마지막 두 줄에서 메모리와 저장 공간을 확인합니다.

일반적인 64비트 PC에서는 x86_64, 64비트 Ubuntu를 설치한 Raspberry Pi 4에서는 aarch64가 표시될 수 있습니다.

## 15. APT로 폴더 구조를 보여 주는 tree 설치하기

**노트북 터미널   설치 권한이 있는 경우**  
패키지 목록을 새로 받은 뒤 tree를 설치하고 버전을 확인합니다.

~~~bash
sudo apt update
sudo apt install tree
tree --version
~~~

sudo가 암호를 물으면 노트북 계정의 암호를 입력합니다. 화면에 글자가 표시되지 않아도 정상입니다.

apt update는 설치 가능한 패키지 목록을 갱신합니다. apt upgrade는 설치한 패키지를 업그레이드합니다. 이번에는 tree만 설치합니다. 설치 권한이 없으면 마지막 실습에서 ls -R을 사용하세요.

## 16. 셸이 기억하는 환경변수 확인하기

**노트북 터미널**  
환경변수는 프로그램이 참고하는 이름과 값입니다. 아래 명령으로 현재 값을 읽습니다.

~~~bash
echo "$HOME"
echo "$USER"
echo "$PATH"
export TURTLEBOT3_MODEL=waffle
echo "$TURTLEBOT3_MODEL"
~~~

HOME은 홈 폴더, USER는 사용자 이름, PATH는 실행 파일을 찾는 경로입니다. 마지막 값은 waffle입니다.

export는 현재 셸과 이 셸에서 새로 실행한 프로그램에 값을 전달합니다. 등호 앞뒤에 공백을 넣지 마세요.

## 17. 현재 터미널에서 ROS 2 환경 불러오기

**ROS 2 Humble이 설치된 기기**  
source로 ROS 설정을 불러오고, 30 대신 본인 조에 배정된 번호를 입력합니다.

~~~bash
source /opt/ros/humble/setup.bash
echo "$ROS_DISTRO"
export ROS_DOMAIN_ID=30
echo "$ROS_DOMAIN_ID"
~~~

humble과 배정받은 번호가 나오면 됩니다. 같은 조의 로봇과 노트북은 같은 번호를 사용합니다.

setup.bash가 없으면 ROS 2 설치 여부를 먼저 확인합니다. 로봇과 노트북은 네트워크에서도 서로 통신할 수 있어야 합니다.

## 18. 새 터미널에서도 같은 설정 사용하기

**선택 실습   Bash 설정 파일**  
nano ~/.bashrc로 파일을 엽니다. 같은 설정이 없는지 확인하고 필요한 줄만 맨 아래에 적습니다.

~~~bash
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=30
export TURTLEBOT3_MODEL=waffle
~~~

조 번호를 맞춘 뒤 저장합니다. 터미널로 돌아와 source ~/.bashrc를 실행하고 값을 다시 확인하세요.

~/.bashrc는 대화형 Bash가 시작될 때 읽는 사용자 설정 파일입니다. 기존 조 번호가 있으면 해당 줄만 수정합니다. ROS 2가 설치되지 않았다면 첫 줄을 추가하지 않습니다.

## 19. SSH로 노트북에서 로봇에 접속하기

**같은 실습용 Wi-Fi에 연결**

노트북에서 SSH로 접속하면 로봇에 모니터를 달지 않아도 명령을 입력합니다. 같은 터미널이라도 접속 전에는 노트북이, 접속 후에는 라즈베리파이가 명령을 실행합니다. 어느 기기인지 헷갈릴 때는 hostname을 입력해 기기 이름부터 확인하세요.

## 20. 접속한 기기가 내 로봇인지 확인하기

**노트북 터미널   계정과 기기 이름은 예시**  
첫 두 줄은 노트북에서 실행합니다. 본인 계정과 주소로 바꾼 뒤 SSH에 접속하세요.

~~~bash
hostname
ssh gnetbot009@gnet009.local
~~~

접속 후 로봇에서 실행합니다.

~~~bash
hostname
whoami
exit
~~~

노트북으로 돌아온 뒤 확인합니다.

~~~bash
hostname
~~~

접속 후 로봇 이름과 계정을 확인합니다. exit로 연결을 끝내면 다시 노트북 이름이 표시됩니다.

처음 접속할 때는 키 지문을 강사와 대조해 일치할 때만 승인합니다. SSH 로그인에는 라즈베리파이 계정의 비밀번호를 씁니다. 기기 이름을 찾지 못하면 강사에게 할당된 IP 주소를 확인하세요.

## 21. 실습 3  USB 장치 연결 전후 비교하기

로봇을 정지하고 강사가 지정한 USB 장치로 실습합니다. 장치를 꽂을 컴퓨터에서 연결 전과 연결 후에 각각 lsusb를 실행하세요.

~~~bash
lsusb
ls /dev/ttyUSB* /dev/ttyACM*
~~~

장치 번호는 다를 수 있습니다. 직렬 통신 장치가 아닌 카메라 등은 위 목록에 나타나지 않을 수 있습니다. USB 목록에도 변화가 없으면 케이블과 포트를 확인합니다.

## 22. 종합 실습  Python 파일을 저장할 폴더 만들기

**SSH 접속을 종료한 노트북 터미널**  
홈 폴더 아래에 ros2_ws를 만들고 src 안에 연습 폴더를 준비합니다.

~~~bash
mkdir -p ~/ros2_ws/src/linux_practice
cd ~/ros2_ws/src/linux_practice
pwd
nano hello.py
~~~

pwd 결과가 /ros2_ws/src/linux_practice로 끝나는지 확인합니다. 마지막 명령은 편집기를 엽니다.

ros2_ws는 작업 공간이고 src에는 소스 파일을 모읍니다. 지금은 폴더와 Python 파일만 만듭니다.

## 23. hello.py에 첫 프로그램 작성하기

**nano 편집기 안에 입력**  
아래 두 줄을 입력합니다. print는 괄호 안의 문자열을 화면에 출력합니다.

~~~python
print("Hello FuelLogic!")
print("Welcome to ROS 2 Education.")
~~~

Ctrl + O, Enter, Ctrl + X 순서로 저장하고 편집기를 닫습니다.

큰따옴표와 닫는 괄호까지 정확히 입력하세요.

## 24. 프로그램 실행과 폴더 구조 확인하기

**노트북 터미널   linux_practice 폴더**  
첫 명령으로 프로그램을 실행한 뒤 작업 공간으로 이동해 파일 위치를 확인합니다.

~~~bash
python3 hello.py
cd ~/ros2_ws
tree src
~~~

두 문장이 출력되고 src 아래 linux_practice 폴더 안에 hello.py가 보이면 성공입니다.

실행 결과

~~~text
Hello FuelLogic!
Welcome to ROS 2 Education.
~~~

tree가 설치되지 않았다면 ls -R src로 확인합니다.

## 25. 오류 메시지에서 해결 방법 찾기

**파일이 없을 때**  
No such file or directory pwd와 ls를 차례로 실행해 현재 폴더와 파일 이름을 확인합니다.

**명령이 없을 때**  
command not found 철자와 설치 상태를 확인합니다. ROS 명령이라면 설정을 불러왔는지도 확인합니다.

**권한이 없을 때**  
Permission denied whoami와 ls -l로 계정과 권한을 확인합니다. 관리자 권한이 필요하면 강사에게 묻습니다.

## 26. 스스로 확인하는 마지막 미션

**기기 확인**  
현재 터미널이 노트북인지 로봇인지 어떻게 알아낼까요? hostname으로 기기를 확인하고 whoami로 로그인 계정을 확인합니다.

**파일 찾기**  
홈 폴더에서 hello.py를 다시 찾을 수 있나요? cd ~/ros2_ws/src/linux_practice로 이동하고 ls로 파일을 찾습니다.

**프로그램 수정**  
hello.py의 첫 문장을 내 이름이 들어간 인사말로 바꿔 보세요. nano로 수정하고 python3 hello.py를 실행해 달라진 결과를 확인합니다.

## 참고 자료

[Ubuntu 릴리스 주기](https://ubuntu.com/about/release-cycle) · [ROS 2 Humble Ubuntu 설치 안내](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html)
