# Background
이 문서는 solid-server 의 기본적인 백그라운드 지식에 대한 문서입니다.

## Index
이 문서에서 다룰 내용의 목차는 다음과 같습니다.
1. [Server Info](#Servers)
2. [Server Specs](#Specs)
3. [History](#History)
4. [Setup Brief](#Setup)
5. [Conclusion](#Conclusion)

## Servers
국제관 202호에는 다음의 서버들이 존재합니다.
- Assam 서버: (`assam.dankook.ac.kr` 를 통해 SSH로 접속할 때 사용되는 서버)
- 일반 서버 * 10: [Kubernetes](https://kubernetes.io/en/) 의 worker node 와 master node
- GPU 서버 * 1: 아직 할당되지 않은 서버

## Specs 
각 서버의 스펙은 다음과 같습니다.

> 비밀번호와 계정은 여기 공유하지 않습니다!!!

|Server Name|CPU|RAM|Storage|ETC|Server Model|Count|
|--|--|--|--|--|--|--|
|Assam|Intel(R) Xeon(R) CPU E5-2630 v2 @ 2.60GHz|48GB|대략 5TB| N/A|N/A|1|
|일반|Intel(R) Xeon(R) Silver 4210R CPU @ 2.40GHz|256GB|1TB SSD|N/A| MR-1304W| 10|
|GPU| Intel(R) Xeon(R) Silver 4210R CPU @ 2.40GHz|128GB|960GB SSD|RTX 3090 / 24GB GDDR | MX-621D8A| 1|


### IPs & Types
> 모든 IP는 국제관 내부의 IP 이므로, 외부 IP가 아닙니다!
 
|서버 타입|Hostname|OS|ip|Type|
|--|--|--|--|--|
|Assam|assam|ubuntu 16.04.7|220.149.244.144|Assam Server
|일반|Cloud-01|ubuntu 20.04.2 server|172.20.41.151|Worker Node|
|일반|Cloud-02|ubuntu 20.04.2 server|172.20.41.152|Worker Node|
|일반|Cloud-03|ubuntu 20.04.2 server|172.20.41.153|Worker Node|
|일반|Cloud-04|ubuntu 20.04.2 server|172.20.41.154|Worker Node|
|일반|Cloud-05|ubuntu 20.04.2 server|172.20.41.155|Worker Node|
|일반|Cloud-06|ubuntu 20.04.2 server|172.20.41.156|**Master Node**|
|일반|Cloud-07|ubuntu 20.04.2 server|172.20.41.157|Worker Node|
|일반|Cloud-08|ubuntu 20.04.2 server|172.20.41.158|Worker Node|
|일반|Cloud-09|ubuntu 20.04.2 server|172.20.41.159|Worker Node|
|일반|Cloud-10|ubuntu 20.04.2 server|172.20.41.160|Worker Node|
|GPU|AI-01|ubuntu 20.04.2 Desktop|172.20.41.171|Not Assigned|


## History
`assam.dankook.ac.kr` 서버의 대략적인 역사는 다음과 같습니다. 
### Before solid-server
solid-server 이전에는 1대의 물리적인 서버를 이용하여 Assam 서버를 구성하였습니다. 이때의 구성은 다음과 같습니다.

![image](https://user-images.githubusercontent.com/49092508/185842427-defc9003-a46f-49af-a6f6-78cf6dff1722.png)

단일 서버인 Assam 서버에서 여러개의 유저들을 생성하고, 이 유저들이 하나의 물리적인 머신을 다 같이 사용하는 구조였습니다. 

이렇게 한개의 서버에 여러명의 유저를 할당하며 서버를 공유하는 방식에는 여러 단점이 존재했습니다. 

- **`sudo` 불가능**: 예를 들어 `sudo apt-get` 을 통해 본인이 원하는 패키지 설치가 불가능했습니다.
- **대형 사고**: 한사람이 `sudo rm --no-preserve-root -rf /*` 와 같은 대형 사고를 내면 모두가 같은 머신을 사용했기에 이용에 지장이  있었습니다.
- **보안 이슈**: 가령 `chmod 777`과 같이 permission 설정을 잘못한 경우, 다른 유저가 허락 없이 타인의 디렉토리에 접근 및 수정이 가능했습니다.
- **유저 수**: 재학생, 졸업생, 및 기타 계정들을 모두 포함하게 되어서, 서버에 유저 수가 너무 많아졌습니다.  2014년부터 유지되던 서버이기에 너무 많은 사람들이 사용을 했고, 포화상태가 되었습니다. 


### After solid-server
이후 다수의 물리적인 서버를 추가하여 서버를 증축하게 되었습니다. 이에 따라 Kubernetes 로 운영되는 solid-server 를 도입하며 다음과 같은 구조로 바뀌었습니다.

![image](https://user-images.githubusercontent.com/49092508/185842520-70e91223-dd73-4157-b023-b75e5dcec258.png)


1. 각 물리적인 서버에 Kubernetes 의 worker node 관리 프로그램인 Kublet 을 설치합니다.
2. Kublet 에서 각 유저들에게 pod 를 생성합니다.
3. 각 유저들에게 생성된 pod 의 경우,  [Ubuntu Docker](https://hub.docker.com/_/ubuntu) 를 사용하게 container 를 생성합니다.
4. 이를 통해, 각 유저간의 container 는 서로 격리 (isolated) 된 상태를 유지합니다.
5. Assam 서버에 SSH 를 통해서 연결을 하면, Assam 서버에서 SSH 를 통해서 다시 해당 유저의 pod 로 연결해줍니다. 이를 통해 유저는 본인의 pod 에 접근이 가능합니다.

이렇게 다수의 Kubernetes 클러스터를 통해 pod 에 Ubuntu Docker 이미지를 생성하는 것은 다음의 장점이 있습니다.

- **`sudo` 가능**: 각 유저가 관리하는 본인의 Ubuntu 환경에 대한 자유도가 많이 높아집니다. 가령 원하는 패키지를 설치하고, 리눅스를 관리할 수 있는 폭이 늘어납니다. 
- **대형 사고 방지**: 각 유저가 별도의 격리된 Docker container 를 사용하기 때문에, 한개의 pod 또는 Docker container 에 문제가 생기거나 큰 대형 실수를 한다고 해도,  다른 유저들에게 영향을 끼치지 않습니다.
- **보안 이슈 방지**: 각 유저가 별도의 격리된 Docker container 를 사용하기에, 서로 다른 container 끼리의 permission 등에 대한 이슈들이 없어집니다.
- **Scalability**: 만일 학과 서버를 사용하는 사용자의 수가 늘어나는 경우, Worker node 만 추가하면 되기 때문에 확장성이 더 뛰어납니다.

이렇게 solid-server 는 각 Ubuntu 이미지가 들어가 있는 Docker container 들을 효율적으로 관리하기 위해, 오케스트레이션(orchestration) 소프트웨어인 [Kubernetes](https://kubernetes.io/en/)를 사용하게 되었습니다.

Kubernetes 를 운영하는 설정에 대한 간략한 내용은 [다음 섹션](#Setup)에서 확인할 수 있습니다. 자세한 설정에 대해서는 [Setup.md](./setup.md) 를 확인해주세요

## Setup
>> 이 내용에는 확인이 조금 필요한 부분이 많습니다! 중간에 오류가 있다면 말씀해주시면 수정하겠습니다.

예시 시나리오를 통해 간단하게 설정을 정리했습니다.
> 학생 홍길동이 본인의 계정인 `gildong` 을 생성한 경우

### Assam Server
`assam.dankook.ac.kr` 에 접속하기 위한 계정을 생성하는 구조는 다음과 같습니다.

![image](https://user-images.githubusercontent.com/49092508/186149957-5cd1c498-ec38-4439-9345-b3f6fc08abd5.png)

1. 일반적인 리눅스 계정 관리 방법과 같이, 계정 `gildong` 을 생성합니다.
2. 이를 통해 홍길동 학생은 Assam 서버에 SSH 를 통해 접근할 수 있게 됩니다.

### Solid-server
solid-server 의 다음의 그림으로 간단하게 표현될 수 있습니다.

#### 1. 초기 생성 단계
초기에 solid-server 의 Kubernetes 클러스터에 홍길동 학생을 위한 새로운 pod 를 생성하는 과정입니다.

![image](https://user-images.githubusercontent.com/49092508/185842577-1cb1a4fc-a0e0-4a29-8ea9-d8478cace73c.png)

1. Master node 인 6번 일반 서버가 Kubernetes 로 pod 를 생성하기 시작합니다
2. [MetalLB](https://metallb.universe.tf/) 를 통해 Worker node 사이의 load balancing 을 진행합니다.
3. Load balancer 가 예를 들어 Worker node 1 에 pod 를 deploy 합니다.
4. Worker node 의 Kublet 을 통해 pod 를 deploy 합니다.
5. 이에 따른 홍길동 학생의 [Service](https://kubernetes.io/docs/concepts/services-networking/service/) 가 생성됩니다.
6. Deploy 된 pod 안에는 Ubuntu Docker Image 가 생성됩니다.
7. pod 의 volume 으로 현재 NAS 에 저장공간을 mount 한 상태입니다. (이 이유는 **3. 이사 단계** 를 확인해주세요) 

#### 2. 유지 단계
홍길동 학생의 pod 가 다음의 그림처럼 Worker node 1에서 잘 운영이 되고 있습니다.

![image](https://user-images.githubusercontent.com/49092508/185842604-a50db81a-8e78-4dcc-8990-5325f60634bb.png)

#### 3. 이사 단계
MetalLB 가 load balancing 을 위해서 pod 의 위치를 다른 Worker node 로 이동하는 일이 생깁니다. 

![image](https://user-images.githubusercontent.com/49092508/185842634-9e638e35-6d88-40ad-bfdc-e68da1a76adc.png)

1. Worker node 1 에 있던 pod 를 MetalLB 는 어떠한 이유 때문에 2번 Worker node 로 이동하려고 합니다.
2. *이사 단계*의 이유 때문에, solid-server 에서는 각 pod 의 IP 를 부여하여 관리하는 대신, [service](https://kubernetes.io/docs/concepts/services-networking/service/) 를 통해 관리합니다. 그렇게 된 이유는 [여기](https://kubernetes.io/docs/concepts/services-networking/service/#motivation)를 확인해주세요.
3. *이사 단계*의 이유 때문에, 현재 solid-server 는 volume 을 local node 에 저장하지 않습니다. 대신 각 pod 를 NAS 의 저장 공간에 mount 를 시킵니다. 만일 local node 에 pod 의 volume 을 생성하면, *이사 단계* 동안 모든 volume 의 데이터 또한 같이 이동시켜야 됩니다.

#### 4. 정착 단계
MetalLB 에 의해 다른 Worker node 로 옮겨진 pod 는 새로운 곳에서 정착을 하게 됩니다. 그리고 이전처럼 다시 운영이 됩니다. (필요에 의해서는 **3. 이사 단계** 를 여러번 다시 진행할 수 있습니다)

![image](https://user-images.githubusercontent.com/49092508/185842664-f1d76e47-3e01-41ac-bc9d-5006c554eb89.png)

1. 홍길동 학생의 pod 가 IP 개념이 아닌 service 개념으로 운영되기 때문에, 해당 pod 에 대한 접근은 동일합니다.
2. NAS 에 저장공간이 mount 되어있기 때문에, 홍길동 학생의 pod 의 데이터는 유지가 됩니다. 

### Assam <-> Solid-server 
홍길동 학생이 본인의 pod 에 접근하기 위해서 다음의 그림과 같이 작동합니다.

![image](https://user-images.githubusercontent.com/49092508/186149817-09cd0a91-90a7-4888-ab2c-d39b49f5964c.png)
> `assam.dankook.ac.kr` 을 지나서 Assam 서버에 들어오면 이제 외부 IP 가 아닌, **내부 IP** 입니다. 따라서 내부의 Pod 에 대한 접근은 외부 IP 로 직접 할 수 없습니다.

1. `gildong` 계정이 생성되고 나서 Kubernetes 에 홍길동 학생을 위한 pod 가 생성된 다음의 일입니다.
2. Kubernetes 의 홍길동 학생의 pod 에 SSH 서버를 설치합니다. (Pod 가 여러개가 존재할 수 있기 때문에, 홍길동 학생의 SSH 서버는 IP 가 중복되지 않게 하기 위하여 예를 들어 `55555` 번 포트를 사용합니다)
3. 해당 해당 pod 의 SSH 서버에 접근할 수 있는 [public key](https://phoenixnap.com/kb/ssh-with-key) 를 생성합니다.
4. 이후 이 public key 를 저장해놓습니다. 
5. 홍길동 학생이 본인의 Ubuntu pod 에 접근하기 위해서는 먼저 `assam.dankook.ac.kr` 인 Assam 서버에 SSH 를 통해 로그인 합니다.
6. Assam 서버에 `gildong` 계정은 자동으로 public key 를 이용하여 본인의 Ubuntu   pod 에서 돌아가는 SSH 서버에 접속을 합니다.
> 만일 public key 로 로그인을 하는 것이 아니라, 아이디 + 비밀번호을 통해 Ubuntu pod 의 SSH를 로그인하게 된다면, 홍길동 학생의 입장에서는 Assam 을 통할 때 한번, 그리고 Assam 에서 Solid 서버로 넘어갈 때 한번, 총 두 번 SSH 로그인을 해야합니다. *(우리의 목표 중 하나는 홍길동 학생이 이 사실을 알지 못하게 하는것!)*

## Conclusion
Background 에 대한 마무리이자 간단한 요약입니다.

1. Solid-server 는 Kubernetes 를 통해 pod 단위로 운영한다.
2. 각 pod 에는 Ubuntu Docker Image 가 deploy 되고, 각 유저들은 해당 Docker image 에 접근을 한다. 
3. 이를 통해 각 유저들은 격리된 (isolated) container 환경에서 작업을 하게 된다.
4. 각 Docker 를 통해 돌아가는 Ubuntu 에는 SSH 서버가 동작하고, 이 SSH 서버로 들어갈 수 있게 중계해주는 것이 Assam 서버이다.

더 자세한 내용에 대해서는 다음의 링크들을 확인해주세요.

- [Docker](./Docker.md) - 기본적인 Docker 에 대한 내용입니다.
- [Kubernetes](Kubernetes.md) - 기본적인 Kubernetes 에 대한 내용입니다.
- [Solid-Server setup](setup.md) - Solid-Server 의 설정에 대한 내용입니다.

### Issues & PR
오류 또는 잘못된 내용이 있다면, Issue 또는 PR 을 부탁드립니다.
