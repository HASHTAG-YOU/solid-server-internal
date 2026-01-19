# Docker
이 문서는 solid-server 에서 동작하는 Docker 에 대한 문서입니다.

## Background
[Background](./Background.md) 를 통해 소개한 것 처럼, 각각의 pod 에서 동작하는 container 들은 [Docker](https://www.docker.com/) 로 구성이 되어있습니다.

## Index
이 문서에서 다룰 내용의 목차는 다음과 같습니다.
1. [Docker Basic](#docker-basic)
2. [Docker Image](#docker-image)
3. [Docker Setup](#docker-setup)

## Docker Basic
> Docker 를 공부하는 것이 주된 목적이 아니고, 이는 Kubernetes 의 Pod 를 deploy 할 때 사용되는 수단이기 때문에 자세한 설명은 하지 않겠습니다. (자세한 내용은 [이 영상](https://www.youtube.com/watch?v=jPdIRX6q4jA&)을 확인해주세요)

Docker 의 기초적인 내용에 대해서 설명합니다. 

Docker 는 container 를 위한 도구입니다. 이는 여러 특징이 있지만, 중요하다고 생각되는 특징은 다음과 같습니다.

- **빠르고 가벼움**: 기존의 Hypervisor 가 생성하는 VM 들에 비해 저장 공간을 적게 사용하고, 공유된 자원을 사용하기에 빠르고 가볍습니다.
- **배포가 편함**: Docker 가 가볍고 빠르기 때문에, 배포가 편합니다. 가령 `docker pull ubuntu` 한번이면 docker 에서 Ubuntu 를 사용할 수 있게 됩니다.

## Docker Image
> Docker 이미지는 언제든 설치하는 내용과 순서가 바뀔 수 있습니다. 변동시 여기 내용도 같이 바꿔주세요.

현재 Solid-server 에서 Pod 를 deploy 할 때 사용되는 Docker image 는 조태규 선배님이 만드신 [gooday2die/ubuntu_modified:latest](https://hub.docker.com/r/gooday2die/ubuntu_modified/tags) 이미지를 사용합니다. 

이는 기본  [ubuntu](https://hub.docker.com/_/ubuntu) Docker 이미지에 solid-server 를 위한 이런 저런 설정을 포함합니다. `myubuntu` 이미지를 `docker pull` 하게 되면 다음의 명령어들이 Docker 의 명령어 처리를 통해 순차적으로 Docker 의 ubuntu 에서 실행됩니다.

사용하는 Docker image 의 경우 다음의 작업을 절차적으로 진행합니다.
- Ubuntu docker image 다운로드
- 기본 package 설치 (`openssh-server`, `build-essential`, `nano`, `git`)
- MOTD 설정
- user, passwd 설정
- `openssh-server` 설정

해당 image 의 Dockerfile 은 [여기](../Solid-server/Docker/) 를 참고해주세요. 


## Docker Setup
Kubernetes 의 container 를 Docker 로 사용하기 위해서 Kubernetes 설치하기 전, Docker 를 모든 node 가 돌아가는 물리적인 서버에 설치해줘야 합니다. (Worker node 뿐만 아니라 master node 또한 설치해줘야 합니다.)

> **[주의!!]** `sudo apt-get docker` 를 통해 설치하는게 아닙니다! ([여기](https://stackoverflow.com/questions/30379381/docker-command-not-found-even-though-installed-with-apt-get) + 삽질로 알게 된 내용)

> 해당 내용들의 대부분은 https://docs.docker.com/engine/install/ubuntu/ 를 참고한 내용 + 삽질의 내용입니다.

> 해당 설치 과정은 Ubuntu 에서 설치시 사용하는 과정입니다! 만일 CentOS, 등 다른 dist 를 사용하신다면, Docker 공식 홈페이지에서 확인해주세요.

### 설치 이전
설치하기 전에, Kubernetes 에서 지원하는 Docker 버전을 꼭 확인해주시기 바랍니다. 만일 Docker 버전이 너무 오래된 버전이라면 다음의 명령어를 통해 기존의 설치를 삭제할 수 있습니다.

```bash
 sudo apt-get remove docker docker-engine docker.io containerd runc
```

### 설치 과정 - 간편 :smile:
```bash
sudo curl -sSL https://get.docker.com/ | sh
```
간편하게 Docker 를 설치하는 shell 파일이 존재합니다. (*이게 존재한다는걸 수동으로 설치하고 나서 알았음........*)

명령어를 실행하고, 그냥 쉬고 있으면 Docker 가 알아서 설치 되어있을겁니다.


### 설치 과정 - 조금 불편 :angry:
다음의 방법을 통해 **수동**으로 Docker 를 설치할 수 있습니다. 

```bash
sudo apt-get update
sudo apt-get install \
    ca-certificates \
    curl \
    gnupg \
    lsb-release
```

를 통해 apt-get 을 업데이트하고, 기본 필요한 package 를 설치합시다.  (매번 `y` 누르기 귀찮으시면 `-y` 파라메터를 넣어줍시다)

```bash
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
```

를 통해 Docker 의 공식 GPG Key 를 추가합시다. GPG Key 가 궁금하시다면 [여기](https://www.gnupg.org/) 를 확인해주세요.

> 여기서 주의하실 내용이 `https://download.docker.com/linux/ubuntu/gpg` 에서, 만일 ubuntu 가 아닌 예를 들어 CentOS 를 사용하시는 경우, `https://download.docker.com/linux/centos/gpg` 이런식으로 `/linux` 다음의 디렉토리를 변경해야 합니다!

```bash
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
```
를 통해 repository 를 설정합시다. 

> 여기서도 주의하실 내용은 `https://download.docker.com/linux/ubuntu/gpg` 에서, 만일 ubuntu 가 아닌 예를 들어 CentOS 를 사용하시는 경우, `https://download.docker.com/linux/centos/gpg` 이런식으로 `/linux` 다음의 디렉토리를 변경해야 합니다!


```bash
sudo apt-get update
sudo apt-get install docker-ce docker-ce-cli containerd.io docker-compose-plugin
```
를 통해 설정된 repository 에서 docker 를 설치할 수 있습니다.
> 위의 repository 를 설정하는 과정을 건너뛰고 그냥 `sudo apt-get install` 을 돌리신다면 package 를 찾지 못하여 설치를 못합니다.

### Docker 설치 확인
자, 위의 모든 Docker 설치 과정 중에서 빨간 글짜 하나도 없이 모든게 잘 동작이 되었다면, 이제 Docker 가 잘 설치가 되었는지 확인해볼 시간입니다.

```bash
docker --version
```

를 한번 테스트 해봅시다.
```
Docker version 20.10.17, build 100c701
```
요렇게 버전 정보가 나온다면 잘 설치가 된거라고 볼 수 있습니다.

### 정상
```
Unable to find image 'hello-world:latest' locally
latest: Pulling from library/hello-world
2db29710123e: Pull complete
Digest: sha256:7d246653d0511db2a6b2e0436cfd0e52ac8c066000264b3ce63331ac66dca625
Status: Downloaded newer image for hello-world:latest

Hello from Docker!
This message shows that your installation appears to be working correctly.

...

Share images, automate workflows, and more with a free Docker ID:
 https://hub.docker.com/

For more examples and ideas, visit:
 https://docs.docker.com/get-started/

```

### 에러 1
```
Cannot connect to the Docker daemon at unix:///var/run/docker.sock. Is the docker daemon running?
```

Docker 안에서 Docker 를 돌리면 나오는 에러입니다. [여기](https://blog.dasomoli.org/docker-docker-in-docker%EC%9D%98-permission-denied-%EB%AC%B8%EC%A0%9C/) 와 [여기](https://stackoverflow.com/questions/42164653/docker-in-docker-permissions-error) 를 확인해주세요.
