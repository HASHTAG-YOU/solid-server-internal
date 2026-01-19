# Kubernetes
이 문서는 Kubernetes 를 설정하고 클러스터를 구축하는 방법에 대한 문서입니다.

> 학기 시작 직전 solid-server 를 고장낼 수 없기 때문에, 이 문서는 개인 컴퓨터 3대로 solid-server 의 설정을 하나 하나 따라하면서 처음부터 클러스터를 구축했습니다. 이 클러스터를 구축하면서 하나씩 정리하게 된 문서가 바로 여러분이 보시는 이 문서입니다.

> 혹시라도 이 내용을 Raspberry Pi 로 구현하고 Kubernetes 를 Raspbian 으로 운영할 생각이 있는 사람들은 당장 그만두시길 추천합니다. *(ARM64 + Kubernetes = 대환장파티)* 차라리 그냥 AMD64 에 Ubuntu 를 올리시고, 그걸 가지고 테스트 하는걸 추천합니다.

## Testing Environment
- 저렴한 라우터 하나 [쿠팡](https://www.coupang.com/vp/products/1403897495)
- 연구실 PC 2대 (Worker node x 1, Master node x 1)
- OS: Ubuntu 20.04 (Solid-server 과 버전을 맞춤)

> Kubernetes, Calico, MetalLB 의 경우 Solid server 와 버전이 조금 다를 수 있습니다.

- Kubernetes 버전 : v4.5.7
- Calico 버전 : v3.24.1
- MetalLB 버전 : v0.13.4

> 테스트 기간은 2022년 8월 말 ~ 9월 초 입니다.


## Disclaimer
이 문서는 2022년 8월 말을 기준으로 작성된 문서입니다. 이 문서를 언제 읽으실지 모르겠지만, 읽으시기까지 시간이 오래 지났다면 조금 outdated 되었을 수 있으니, 참고용으로만 사용해주시기 바랍니다.

또한 작성자는 Kubernetes 의 전문가가 아니기 때문에, 틀리거나 잘못된 내용들이 포함될 가능성이 있습니다.

## Info
Kubernetes 는 Docker 와 같은 container 들을 관리하고 정리하는 orchestration 툴입니다. Kubernetes 의 기초 내용 (가령 pod 가 뭔지, node 가 뭔지, Docker 가 뭔지) 에 대해서는 이미 어느정도 안다는 가정을 하고 진행하겠습니다.

## Index
1. [Kubernetes Setup](./1_Setup/): Kubernetes Cluster 를 구축하는 방법에 대한 내용을 포함하는 문서입니다.
2. [Troubleshooting](./Troubleshooting.md): Kubernetes Cluter 를 구축하며 생기는 문제들 (기존에 생겼던 문제들) 을 해결하는 방법을 적어놓은 문서입니다.
3. [Cheatsheet](./Cheatsheet.md): Kubernetes 에서 사용하는 기본적인 명령어를 정리한 문서입니다.
