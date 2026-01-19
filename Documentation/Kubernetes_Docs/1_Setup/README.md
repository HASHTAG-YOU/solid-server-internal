# Setup
Kubernetes cluster 를 구축하는 내용을 포함한 디렉토리입니다.

## Index
> 각 문서는 이전 문서의 설치 과정이 성공적으로 진행되었다고 가정하고 진행합니다. 예를 들어, 4의 과정을 진행하는데 3의 과정이 제대로 설정이 되어있지 않았다면, 3의 에러를 먼저 해결하고 4의 과정을 진행해주세요. 건너뛴다고 해결될 문제는 아닙니다. 
1. [Installation](./0_Installation.md): 기초적으로 `kubeadm`, `kubectl`, `kubelet` 을 설치하는 과정을 언급합니다
2. [Basic](./1_Basic.md): Installation 과정에서 언급된  `kubeadm`, `kubectl`, `kubelet` 이 무엇인지에 대해 간단하게 소개하는 문서입니다.
3. [Cluster Setup](./2_Setup.md): 기본적으로 Master node 를 통해 cluster 를 구축하고, Worker node 를 Master node 의 cluster 에 참여(join) 하게 하는 방법을 소개하는 문서입니다.
4. [Network Setup (CNI)](./3_Network_Setup_CNI.md):  Solid-server 에서 사용하는 CNI 인 Calico 를 설치하고 이를 통해서 모든 container 들을 연결하는 CNI 를 설치 및 설정하는 방법에 대한 문서입니다.
5. [Network Setup (LB)](./4_Network_Setup_LB.md):  Solid-server 에서 사용하는 Loadbalancer 인 MetalLB 를 설치하고 이를 설정하는 방법에 대한 문서입니다.
6. [Volume](./5_Volume.md): Solid-server 에서 사용하는 Persistent Volume 과 Persistent Volume Claim 에 대한 내용을 다룹니다.
7. [Deployment](./6_Deployments.md): Solid-server 에서 사용되는 deployment 들과 이를 설정하는 방법에 대해서 다룹니다.
8. [Service](./7_Service.md): Solid-server 에서 사용되는 각 pod 의 deployment 들을 service 로 등록하는 과정에 대해서 다룹니다.

> [Troubleshooting](../Troubleshooting.md): Solid-server 를 운영하며 뿐만 아니라 현재 이 문서화를 만드는 과정에서 Kubernetes 를 사용할 때 생긴 모든 문제와 문제 해결 방법에 대한 문서입니다. 
