# Setup
Master node 에서 Kubernetes cluster 를 형성하고, 각 worker node 들이 cluster 에 참여(join) 하는 방법에 대한 내용을 담은 문서입니다. 

## 1. Master node
### 1. Kubeadm 초기화
Kubelet 의 기존 설정이 남아있을 수 있으니, 이를 먼저 리셋 하는게 필요합니다. 
```
sudo kubeadm reset
sudo rm -rf $HOME/.kube/config
```
을 통해서, 기존에 혹시라도 남아있을지 모르는 데이터를 리셋합시다. 리셋을 하고 나서도 설정 파일은 남아있기 때문에, 이를 직접 `rm -rf` 를 통해서 지워줍시다.

```
sudo kubeadm init
```
을 통해서 Kubelet 을 초기화 해줍니다. 이를 Master node 에서 진행하게 되면 시간이 조금 걸린 후,  다음의 출력이 나옵니다.
```
...
Your Kubernetes control-plane has initialized successfully!
 
To start using your cluster, you need to run the following as a regular user:

mkdir -p $HOME/.kube
sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
sudo chown $(id -u):$(id -g) $HOME/.kube/config
 
Alternatively, if you are the root user, you can run: 

export KUBECONFIG=/etc/kubernetes/admin.conf

You should now deploy a pod network to the cluster.
Run "kubectl apply -f [podnetwork].yaml" with one of the options listed at:

https://kubernetes.io/docs/concepts/cluster-administration/addons/

Then you can join any number of worker nodes by running the following on each as root:

kubeadm join 172.25.244.51:6443 --token a0h4ai.5vla7kst6hh1rd0p \

--discovery-token-ca-cert-hash sha256:df6b8e6b697bde67ff717527d09dfed836fb7cd0106124d2dd6e1a30ba5141a4
```
> 만일 이 출력이 나오지 않고 다른 출력이 나온다면, [Troubleshooting](../Troubleshooting) 의 1번 항목을 확인해주세요.

위 출력에 보면 

```
mkdir -p $HOME/.kube
sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
sudo chown $(id -u):$(id -g) $HOME/.kube/config
```
를 실행하라고 나옵니다. 이를 실행해주세요.
> 이를 실행하지 않으면, `kubectl` 실행시 무조건 `sudo kubectl` 처럼 sudo 권한으로 실행해야합니다.

### 2. Join 토큰 생성
Worker node 는 Kubernetes 의 cluster 에 join 을 하면서 worker node 로 등록이 됩니다. 이렇게 하기 위해서는 Master node 에서 join token 을 생성해야 합니다. 

방금 `kubeadm init` 을 통해서 init 이 끝났으면 이제 master note 에서 join token 을 생성하면 됩니다.

```
sudo kubeadm token create --print-join-command
```
를 통해 join token을 생성하고, 다른 worker node 에서 master node 의 cluster pool 에 join 할 수 있는 명령어를 출력합니다.

>예시 출력
```
kubeadm join 172.25.244.51:6443 --token vpdrbu.exqmlpmb91774dyf --discovery-token-ca-cert-hash sha256:3370c2ef69c6ac1f46c09fb294aea3cfd41244eb3482c09e9f0df306298e73a1
```
이 명령어는 잘 기억해놨다가, worker node 에서 실행시키면 됩니다.

> [0_Installation.md](./0_Installation.md) 에서 언급한 것과 같이 **무조건 무조건 무조건 Master node 의 6443 포트는 열려있어야합니다!!!**

자, 이제 node 의 상태를 확인해봅시다
```
kubectl get nodes
```
입력시 예시 출력으로는 (현재 Master node 만 등록을 해놓은 상태이니까) node 가 하나만 나올겁니다.

```
NAME        STATUS   ROLES           AGE   VERSION
labisu123   NotReady    control-plane   35s   v1.25.0
```

> 만일 이 출력이 안나오고, `The connection to the server localhost:8080 was refused` 와 같은 출력이 나온다면, [Troubleshooting](../Troubleshooting.md) 의 5번 항목을 확인해주세요. 

## 2. Worker node
> 주의 사항입니다! 만일 Master node 의 6443 포트가 열려있지 않으면 안됩니다.
Worker node 에서 Master node 의 6443 포트가 열려있는지, 그리고 해당 포트가 접근 가능한지 확인합시다.

```
sudo nc -zv masternode-ip 6443
```

만일 
```
Connection to 172.25.244.85 6443 port [tcp/*] succeeded!
```
출력이 나온다면 6443 포트가 잘 열려있다는 말이니까, 진행하시면 됩니다. 

```
nc: connect to 172.25.244.85 port 6443 (tcp) failed: No route to host
```
만일 위와 같은 출력이 나온다면, 6443 포트가 열려있지 않다는 말이니까 Master node 에서 포트를 확실하게 열어줘야합니다.


이제 worker node 에서 master node 가 제공한 token 을 이용해서 Kubernetes 클러스터에 join 할 차례입니다.

위의 경우 `sudo kubeadm token create --print-join-command` 시 나온

```
sudo kubeadm join 172.25.244.51:6443 --token vpdrbu.exqmlpmb91774dyf --discovery-token-ca-cert-hash sha256:3370c2ef69c6ac1f46c09fb294aea3cfd41244eb3482c09e9f0df306298e73a1
```

을 통해 cluster 에 join 할 수 있습니다.
> `sudo` 권한이 필요합니다.

```
[preflight] Running pre-flight checks

[WARNING SystemVerification]: missing optional cgroups: hugetlb blkio

[preflight] Reading configuration from the cluster...

[preflight] FYI: You can look at this config file with 'kubectl -n kube-system get cm kubeadm-config -o yaml'

[kubelet-start] Writing kubelet configuration to file "/var/lib/kubelet/config.yaml"

[kubelet-start] Writing kubelet environment file with flags to file "/var/lib/kubelet/kubeadm-flags.env"

[kubelet-start] Starting the kubelet

[kubelet-start] Waiting for the kubelet to perform the TLS Bootstrap...

This node has joined the cluster:
* Certificate signing request was sent to apiserver and a response was received.
* The Kubelet was informed of the new secure connection details.
Run 'kubectl get nodes' on the control-plane to see this node join the cluster.
```

의 출력이 나오면 정상적으로 Kubernetes cluster 에 join 이 끝난 상태입니다! 오예~~

> 만일 이 출력이 나오지 않고 다른 출력이 나온다면, [Troubleshooting](../Troubleshooting.md) 의 4번 항목을 확인해주세요.

## 3. Checking
이제 Master node 에서 정상적으로 Kubernetes cluster 에  worker node 가 참여 되어있는지 확인해봅시다.

```
kubectl get nodes
```
를 사용해주세요.
```
NAME        STATUS   ROLES           AGE     VERSION
isulab321   NotReady    <none>          7m19s   v1.25.0
labisu123   NotReady    control-plane   12m     v1.25.0
```
다음처럼 node 들이 잘 연결되어있다고 뜨면 됩니다.

> 만일 이 출력이 안나오고, `The connection to the server localhost:8080 was refused` 와 같은 출력이 나온다면, [Troubleshooting](./Troubleshooting.md) 를 확인해주세요. 

## 4. Setting status Ready
방금 명령어를 실행하면 `NotReady` 라는 상태를 볼 수 있습니다. 그렇다면 이 node 에서 pod 를 생성할 준비가 되지 않았다는 의미입니다. 이를 해결하기 위해서는 Container Network Interface 를 설정을 같이 해줘야 합니다.

이 내용은 다음 문서에서 다루겠습니다.