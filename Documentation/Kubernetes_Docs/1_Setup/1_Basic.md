# Basic Commands
`kubectl`, `Kubelet`, `Kubeadm` 이 세가지의 기본적인 명령어와 각자의 목적에 대해서 정리한 내용입니다.

공식 홈페이지는 다음과 같이 정의합니다
> -   `kubeadm`: the command to bootstrap the cluster.   
> -   `kubelet`: the component that runs on all of the machines in your cluster and does things like starting pods and containers.
> -   `kubectl`: the command line util to talk to your cluster.

근데 솔직히 이게 너무 애매하게 적혀있기에, Kubernetes 를 사용하며 정리된 내용과 사용 명령어 예시들을 적어놓았습니다.

> 명령어 예시의 경우, 이후 문서화 자료들에도 또 다시 나오는 명령어니, 여기서는 그냥 이런게 있구나 하는 정도로 바라봐주세요.

## Kubectl
Kubernetes 로 구성된 모든 Worker node 와 Master node 를 관리하고 이에 대한 행동들을 처리하는 명령어 입니다. 즉, Kubernetes cluster 와 상호작용하기 위해서 필요한 명령어입니다. 이는 Master node 에만 설치하면 됩니다.
### 명령어
실질적으로 Kubernetes 관리를 할 때 많이 사용되는 명령어입니다. 따라서 해당 명령어들은 알고있으면 좋을 내용입니다. (어차피 조금 하다보면 알게됨 ^^)
> `kubectl get` 명령어들은 `-n` 으로 namespace 를 지정할 수 있고, `-o wide` 옵션으로 상세하게 볼 수 있습니다.
- `kubectl get nodes`: Kubernetes cluster 에 들어와있는 모든 node 들을 보여줍니다.
- `kubectl get pods`: Kubernetes cluster 에서 동작중인 모든 pod 들을 보여줍니다.
- `kubectl get deployments`: Kubernetes cluster 에서 동작중인 모든 deployment 들을 보여줍니다.
- `kubectl get svc`: Kubernetes cluster 에서 동작중인 모든 service 들을 보여줍니다.
- `kubectl get pv`: Kubernetes cluster 에서 동작중인 모든 PV 들을 보여줍니다.
- `kubectl get pvc`: Kubernetes cluster 에서 동작중인 모든 PVC 들을 보여줍니다.
- `kubectl delete (pod, node, svc, pv, pvc, deployments) 해당 이름`: 해당 이름을 가진 Kubernetes 의 무언가를 삭제합니다 (중지한다는 말). `--force` 옵션이 들어가면 강제로 중지합니다.
- `kubectl calico`: 기본 명령어는 아니지만, Calico 를 설치한 이후, Calico CNI 의 제어를 할 수 있는 명령어입니다.
- `kubectl edit 서비스_이름`: 해당 서비스를 편집합니다. (`vim` 편집기가 기본으로 설정되어 있어서 `vim` 에디터로 설정 파일을 편집할 수 있습니다)
- `kubectl apply -f test.yaml`: `test.yaml` 파일을 Kubernetes 에 등록합니다. 해당 `.yaml` 파일은 서비스부터 pv 까지 원하는 내용을 다 포함할 수 있습니다. 
- `kubectl patch service 내용` 해당 service 에 내용을 patch 합니다. Solid server 의 경우 이를 통해 유저들의 pod 를 service 에 등록합니다.
- `kubectl exec -it pod_이름 -- 실행_명령어`: 해당 pod 에 특정 명령어를 실행합니다.
## Kubelet
각 node (Worker node 이건, Master node 이건 상관 없이) 에서 Kubernete 프로그램을 동작하게 하는 기초적인 프로그램입니다. 이는 Docker container 를 포함한 모든 container 들을 직접적으로 관리하는 명령어입니다.

## Kubeadm
Kubernetes 클러스터에서, 각 kubelet 들을 초기화, 설정 등 클러스터의 전반적인 관리를 위한 명령어입니다. 이게 정확히 말하기 조금 애매하니, [여기](https://stackoverflow.com/questions/56211251/what-does-kubeadm-do-exactly) 를 참고해주세요.
### 명령어
> 일부 명령어의 경우 `sudo` 를 한 상태로 해야할 수도 있습니다.
- `kubeadm init`: Kubernetes 를 초기 설정으로 설정합니다.
- `kubeadm reset`: Kubernetes 를 리셋합니다. 리셋 하고 나서는 `~/.kube` 디렉토리도 지워줘야합니다.
- `kubeadm token create --print-join-command`: Kubernetes 의 master node 에서 실행하는 명령어입니다. Kubernetes cluster 에 worker node 가 들어올 때 어떤 명령어를 입력해야하는지 알려줍니다.
