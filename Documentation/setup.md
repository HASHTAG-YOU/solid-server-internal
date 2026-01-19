# Cloud Setup
이 문서는 Assam-Solid cloud 설정에 대한 자세한 내용을 담고 있는 문서입니다.

## Disclaimer
이 Assam-Solid cloud 의 설정은 2022년 9월 10일 기준으로 작성되었습니다. 이후 변화가 되는 내용이 있다면 추가적으로 내용을 보충해주시기 바랍니다.

## Overview
> Isu 라는 일반 유저가 Assam-Solid cloud 에 접근하는 때를 생각해봅시다!

전반적으로 동작하는 원리는 다음과 같습니다.

![image](https://user-images.githubusercontent.com/49092508/189483623-2dd5ecd1-c704-4fd3-8e31-31e628590987.png)

1. Isu 의 컴퓨터에서 PuTTY 또는 `ssh` 명령어를 통해 `assam.dankook.ac.kr` 의 포트 22번으로 SSH 를 합니다.
2. `assam.dankook.ac.kr` 로 SSH 를 하면, Assam 서버에 로그인을 하게 됩니다. 이 방식은 그냥 일반적인 SSH 서버에 로그인을 하는 방식입니다.
3. Assam 서버 내부의 프로그램을 통해서 자동으로 Assam 서버에 로그인 한 유저를 본인의 Container 의 SSH server 로 SSH 시킵니다. (사실상 강제로)
4. 해당 유저가 이 사실을 모르게 하기 위해서 Assam -> Container 의 SSH 시 Public key login 을 진행합니다. (비밀번호를 입력 안한다면 유저의 경우 본인이 SSH 당하는지 알 수 없습니다.)
5. Isu 의 pod 에서 돌아가는 container 의 Ubuntu 환경에 연결이 됩니다.
6. Isu 는 본인의 container 환경에서 Ubuntu 를 사용합니다.

## 1. Assam
Assam 서버의 경우 Assam-Solid cloud 에서 다음의 역할을 합니다.

- 일반 유저들이 `assam.dankook.ac.kr` 을 통해서 SSH 연결을 할 수 있게 함.
- Assam 서버에 연결된 유저들이 Kubernetes cluster 의 본인의 pod 에서 돌아가는 SSH server 에 자동으로 연결되게 함. (별도 제작된 프로그램을 통해서)

Assam 서버에서 동작중인 프로그램은 다음의 flowchart 로 동작합니다.

![image](https://user-images.githubusercontent.com/49092508/189482812-07d7f5b6-5794-466a-8e21-b693a41cf2e2.png)

## 2. Solid
Solid cloud 의 경우 Assam-Solid cloud 에서 다음의 역할을 합니다.

- Kubernetes 를 통해 Ubuntu docker container 를 Pod 로 관리.
- 해당 Ubuntu docker container 애서 SSH 서버를 동작시켜 Assam 에서 해당 Ubuntu docker container 에 연결되게 설정.
- 별도 제작된 HTTP API 서버를 통해서 요청시 새로 유저의 pod deployment 를 삭제 또는 생성.

> 한명의 유저에 대한 그림

![image](https://user-images.githubusercontent.com/49092508/189483590-32f397c4-3be9-4a57-8aeb-4f64ff3efce0.png)

> 여러명의 유저에 대한 그림

![image](https://user-images.githubusercontent.com/49092508/189483887-d9d71ab4-0619-4282-80dd-983a9f96ac89.png)


각 Pod deployment 의 경우 하나의 external IP 를 노출시키기 위해서 모두 하나의 Service 로 동작합니다.

> 위의 그림에서는 `mse-beta` 라는 하나의 이름의 Kubernetes service 를 운영합니다.

Assam-Solid cloud 의 경우 MetalLB 를 통해 하나의 service 에 하나의 external IP 를 부여합니다. 만일 각 유저가 사용하는 pod deployment 를 각각 하나의 service 로 등록하게 된다면, 모든 유저가 하나씩 external IP 를 사용하게 됩니다. 이렇게 동작하면 많은 문제가 발생할 수 있기에, 모든 pod deployment 를 하나의 service 로 등록하여, 한개의 external IP 만 노출 시키고, 각 pod deployment 와는 여러개의 port 를 통해서 연결시키는 방법을 채택했습니다. 이렇게 external IP 를 적게 노출 시키기 위한 이유는 다음과 같습니다.

1. **보안**: 만일 External IP 가 여러개 많이 존재하게 된다면, Solid kubernetes 클러스터에 접근할 수 있는 길이 많아집니다. 따라서 이를 줄이고자 IP 노출을 최소화 합니다.
2. **유동 IP**: MetalLB 의 Address Pool 에 등록된 IP 는 국제관 어딘가에 있는 스위치에서 DHCP 에 의해 할당되는 IP 주소입니다. 따라서 만일 external IP 를 무작정 많이 만들어낸다면, 언젠가는 국제관의 IP 와 충돌이 날 수도 있습니다.
> 만일 국제관의 누군가가 이미 사용하고 있는 IP 를 Kubernetes 의 MetalLB 에서 external IP 로 설정해버린다면, 정상적으로 external IP 할당을 할 수 없게 됩니다. (해당 IP 를 사용하려는 주체가 2개가 되어버리니까요...)
3. **IP 갯수**: 사실상 2의 이유와 비슷한 이유입니다. 각 유저의 pod 를 service 취급하고, 각 유저마다 external IP 를 부여해버린다면, IP 를 너무나 많이 사용하게 됩니다. Solid 서버에게 IP 를 제공하는 스위치의 경우, `172.20.41.1-172.20.41.254` 의 범위의 IP 를 사용할 수 있는데, 각 학생마다 1개의 external IP 를 제공하면, 최대 254명의 유저만 수용할 수 있습니다.

따라서 요약을 하자면:
1. 각 유저의 pod deployment 들을 묶어서 하나의 Kubernetes service 로 등록합니다.
2. 등록된 service 는 MetalLB 에 의해 1개의 external IP 를 부여받습니다.
3. 부여받은 external IP 는 Assam 에서 접근합니다. (이론상 국제관 LAN 을 사용하는 누군가가 IP 의 range 를 scan 하고 해당 external IP 를 찾아낼 수도 있긴 합니다)
