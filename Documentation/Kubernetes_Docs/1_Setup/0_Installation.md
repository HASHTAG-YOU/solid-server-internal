# Installation
> Kubernetes 를 설치하기 이전에 먼저 Docker 를 설치하셔야 합니다. Dockeer 설치는 [Docker.md](../Docker.md) 를 확인해주세요.

```
curl -s https://packages.cloud.google.com/apt/doc/apt-key.gpg | sudo apt-key add
```

로 gpg를 등록합시다.

```
sudo apt-add-repository "deb http://apt.kubernetes.io/ kubernetes-xenial main"
```

로 kubernetes repository 를 등록합시다.

```
sudo apt-get install kubeadm kubelet kubectl
```
로 `Kubeadm`, `Kubelet`, `kubectl` 을 설치합시다.
> repository 설정 안하고 그냥 위의 `apt-get install` 만 한다면 설치가 안됩니다.

> Master node 의 경우 `kubectl` 까지 설치를 하시고, 일반 worker node 의 경우 `kubectl` 는 생략해도 괜찮습니다.

테스트 삼아서 다음의 명령어를 입력해봅시다

```
kubectl version --client
```
만일 

```
Client Version: version.Info{Major:"1", Minor:"23", GitVersion:"v1.23.1", GitCommit:"86ec240af8cbd1b60bcc4c03c20da9b98005b92e", GitTreeState:"clean", BuildDate:"2021-12-16T11:41:01Z", GoVersion:"go1.17.5", Compiler:"gc", Platform:"linux/amd64"}
```

와 같이 출력되면 성공이라고 봐도 괜찮습니다.

Kubernetes 는 다음의 포트들을 사용합니다. 이를 모든 Worker node 와 Master node 에서 열어두시기 바랍니다. [자세한 내용](https://kubernetes.io/docs/reference/ports-and-protocols/)
### Master node 로 Inbound
- 6443 : Kubernetes API Server
- 2379-2380 : etcd server client API
- 10250 : Kubelet API
- 10259 : kube-scheduler
- 10257 : kube-controller-manager
- 179: Calico
```
sudo iptables -I INPUT 1 -p tcp --dport 6443 -j ACCEPT
sudo iptables -I INPUT 1 -p tcp --dport 2370 -j ACCEPT
sudo iptables -I INPUT 1 -p tcp --dport 2380 -j ACCEPT
sudo iptables -I INPUT 1 -p tcp --dport 10250 -j ACCEPT
sudo iptables -I INPUT 1 -p tcp --dport 10259 -j ACCEPT
sudo iptables -I INPUT 1 -p tcp --dport 179 -j ACCEPT
```
위의 명령어로 포트들을 열어줍시다.

### Worker node 로  Inbound
- 10250 : Kubelet API
- 30000-32767 : NodePort Services
- 179: Calico
```
sudo iptables -I INPUT 1 -p tcp --dport 10250 -j ACCEPT
sudo iptables -A INPUT -p tcp --match multiport --dports 30000:32767 -j ACCEPT
sudo iptables -I INPUT 1 -p tcp --dport 179 -j ACCEPT
```
위의 명령어로 포트들을 열어줍시다.

> 포트들을 열지 않고 진행할 시, **많은 문제점**들이 생길 수 있습니다.
