# Troubleshooting
이 문서는 Kubernetes 를 운영하며 발생했던 에러에 및 그 해결법에 대해 정리한 문서입니다. 이 문서에 나오지 않은 내용은 본인이 찾아서 해결하시고 적어주세요.

## 0. 어 뭔가 이상한데?
의 리액션이 나오면 취할 수 있는 옵션은 크게 두가지가 있습니다.
1. `journalctl` : 사용시 자세한 에러 메세지 확인 가능 (ex `journalctl -xeu kubelet`)
2. `systemctl` : 사용시 간략한 에러 메세지 확인 가능 (ex `systemctl status kubelet`)
 
## 1. runtime.v1alpha2.RuntimeService
### 에러 상황 예시
 `sudo kubeadm init` 

### 에러 메세지 예시
```
[init] Using Kubernetes version: v1.25.0
[preflight] Running pre-flight checks
	[WARNING SystemVerification]: missing optional cgroups: blkio
error execution phase preflight: [preflight] Some fatal errors occurred:
	[ERROR CRI]: container runtime is not running: output: E0825 03:12:56.105134    5442 remote_runtime.go:925] "Status from runtime service failed" err="rpc error: code = Unimplemented desc = unknown service runtime.v1alpha2.RuntimeService"
time="2022-08-25T03:12:56Z" level=fatal msg="getting status of runtime: rpc error: code = Unimplemented desc = unknown service runtime.v1alpha2.RuntimeService"
, error: exit status 1
[preflight] If you know what you are doing, you can make a check non-fatal with `--ignore-preflight-errors=...`
To see the stack trace of this error execute with --v=5 or higher
```

###  해결책
```
sudo rm /etc/containerd/config.toml
sudo systemctl restart containerd
sudo kubeadm init
```

## 2. permission denied
### 에러 상황 예시
`kubeadm token create --print-join-command`

### 에러 메세지 예시
```
failed to load admin kubeconfig: open /etc/kubernetes/admin.conf: permission denied
To see the stack trace of this error execute with --v=5 or higher
```

### 해결책
`sudo` 를 가지고 su 의 퍼미션으로 실행

## 3. swap on is not supported 
### 에러 상황 예시
서버를 물리적으로 `reboot` 하고 나서, `systemctl status kubelet` 을 실행했을 시 에러 메세지로 나오는 경우가 많음

### 에러 메세지 예시

```
"command failed" err="failed to run Kubelet: running with swap on is not supported, please disable swap! 
```

### 해결책
```
sudo swapoff -a
```

## 4. kubelet.conf already exists
### 에러 상황 예시
`sudo kubeadm join` 

### 에러 메세지 예시
```
[ERROR FileAvailable--etc-kubernetes-kubelet.conf]: /etc/kubernetes/kubelet.conf already exists
```
### 에러 원인
이미 설정 파일이 존재할 때 즉 이전에 한번 init 상태를 취했을 시 나타남.

**해결 방법**:
```
sudo kubeadm reset
```


## 5. 8080 or 6443 was refused (악명높음)
### 에러 상황 예시
너무 많은 이유와 상황에서 나타날 수 있으므로 분류표를 참고해주시기 바랍니다.

### 에러 알고리즘(?)
나름 지금까지 이 에러가 나왔을 때 발견한 알고리즘과 패턴입니다. 순차적으로 1~ 각 인덱스를 확인하면서 예 또는 아니오 타입으로 생각해보시면 됩니다.

### 1. Master node 에서 발생한 경우 
#### 1. `kubeadm init`를 실행한 이후 다음의 명령어를 입력했나요?
```
mkdir -p $HOME/.kube
sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
sudo chown $(id -u):$(id -g) $HOME/.kube/config
```
안했다면 해당 명령어를 입력하고 실행하려던 명령어를 실행할것. 그래도 안된다면 다음 스텝으로 가주세요.
> `kubectl get nodes` 와 `kubectl get nodes` 는 결과가 다를 수 있습니다. 그러니까 `sudo ` 를 포함한 케이스도 테스트 해보시고, 안한 케이스도 테스트 해보세요.

#### 2. `kubelet` 프로세스가 돌긴 하나요?
```
netstat -nlp | grep 6443
```
을 활용하여, 포트 6443 에서 `LISTEN` 중인 프로세스가 존재하는지 확인하세요. 
- **만일 Port에서 동작중인 프로세스가 없는 경우**

```
sudo systemctl status kubelet
```
을 통해 kubelet 이 동작중인지 확인하세요. 만일 동작중이 아니라면 에러 로그 및 kubelet 이 죽은 이유를 확인하세요.
```
sudo journalctl -xeu kubelet
```
또는 위의 명령어를 통해 kubelet 이 무엇 때문에 죽었는지 확인하세요. 

만일 죽었는 이유를 알게 된다면, 이 Troubleshooting.md 의 내용을 참고하여 수정하고, 그래도 안된다면 혼자 해결 후 이 문서에 추가해주세요.

- **만일 Port에서 동작중인 프로세스가 있는 경우**

다음 스텝으로 가주세요.

#### 3. `6443` 포트가 정말로 정말로 열려있나요?
```
nc -zv 123.123.123.123 6443
```
을 다른 Worker node 또는 일반 PC 를 통해서 실행합시다. `123.123.123.123` 은 Master node 의 IP 를 적으면 됩니다. 즉 Master node 의 IP로 6443 포트가 열려있는지 확인해주세요.

- **만일 결과가 `connection refused` 와 같이 연결이 안된다고 하는 경우**

Master node 에서 6443/TCP 포트를 개방합니다. 이후 다시 실행해봅니다.
```
sudo ufw allow 6443/tcp
```
또는
```
sudo iptables -I INPUT 1 -p udp --dport 6443 -j ACCEPT
```
와 같이 실행하여 6443/tcp 를 개방합니다.

- **만일 결과가 연결이 되고 접근이 가능하다고 하는 경우**

이 케이스는 아직 발생한 적이 없습니다. 이런 일이 생긴 경우 Troubleshooting.md 를 참고하셔서 수정해보시고, 안된다면 내용을 추가해주세요. 화이팅

### 2. Worker node 에서 발생한 경우 
#### 1. `kubeadm join` 를 실행하고 다음의 작업을 했나요?

```
scp /home/masternode/.kube/config targetnode@workernode/home/workernode
```

처럼 scp 를 통해서 Master node 의  `~/.kube/config`  을 Worker node 로 이동시켜준다. (이 명령어는 Master node 에서 실행해야함)

```
mkdir ~/.kube
mv config ~/.kube
sudo chown $(id -u):$(id -g) $HOME/.kube/config
```

처럼  `config`  파일 방금 전송 받은걸  `~/.kube`  디렉토리 안으로 이동시켜준다 (이 명령어는 Worker node 에서 실행해야함.) 이후 permission 설정도 해줍시다.

안했다면 위의 단계를 밟으시고, 그래도 안되면 다음 단계로 넘어가주세요.

#### 2. Master node 의 `6443` 포트가 접근 가능한가요?
```
nc -zv 123.123.123.123 6443
```
을 통해 Master node 의 6443 포트가 열려있는지 확인해주세요. `123.123.123.123` 은 Master node 의 IP 를 적으면 됩니다. 

- **만일 결과가 `connection refused` 와 같이 연결이 안된다고 하는 경우**

Master node 에서 6443/TCP 포트를 개방합니다. 이후 다시 실행해봅니다.
```
sudo ufw allow 6443/tcp
```
또는
```
sudo iptables -I INPUT 1 -p udp --dport 6443 -j ACCEPT
```
와 같이 실행하여 6443/tcp 를 개방합니다.

- **만일 결과가 연결이 성공적으로 잘 된 경우**

이 케이스는 아직 발생한 적이 없습니다. 이런 일이 생긴 경우 Troubleshooting.md 를 참고하셔서 수정해보시고, 안된다면 내용을 추가해주세요. 화이팅

## 6. Nodes not Ready
### 에러 상황 예시
```
kubectl get nodes
```
를 통해 진행한 결과 

### 에러 메세지 예시
```
NAME        STATUS   ROLES           AGE     VERSION
isulab321   NotReady    <none>          7m19s   v1.25.0
labisu123   NotReady    control-plane   12m     v1.25.0
```

### 에러 원인
CNI 설정이 잘못되어있어서 동작이 안되는 상태입니다.

**해결 방법**:
현재 solid-server 는 Calico CNI 를 사용합니다. [Network_setup.md](./3_Network_setup.md)를 확인해주세요.

## 7. Calico 잘못 설정됨
### 에러 상황 예시
```
kubectl get pods -n kube-system
```
를 통해 진행한 결과 

### 에러 메세지 예시
```
calico-kube-controllers-7bdf4bf59d-jp7lr   1/1     Pending   0             29m
calico-node-f9dz7                          1/1     Init:CrashLoopBackOff   0             35m
calico-node-m6rdb                          1/1     Init:Error   0             27m
...
```

### 에러 원인
CNI 설정이 불가능한 상태입니다.

**해결 방법**:
1. Master node, Worker node 등 모든 node 를 물리적으로 돌리고 있는 서버가 `179`번 포트가 열려있는지 확인해주세요

2. Master node 의 `6443` 포트가 열려있는지 확인해주세요.

3. Calico CNI 이전 다른 CNI 가 설치되어있는지 확인해주세요.


## 8. MetalLB CreateContainerConfigError
### 에러 상황 예시
```
kubectl get pods -n metallb-system
```

### 에러 메세지 예시
```
NAME                          READY   STATUS                       RESTARTS       AGE
controller-65ff9c9848-9jjvv   0/1     CrashLoopBackOff             9 (117s ago)   23m
speaker-qkx45                 0/1     CreateContainerConfigError   0              23m
speaker-vdwwx                 0/1     CreateContainerConfigError   0              23m
```

### 에러 원인 - Error: secret "memberlist" not found
다양한 에러 원인이 있을 수 있습니다.
```
kubectl descrive pod speaker-vdwwx -n metallb-system
```
을 통해 pod 내의 에러가 
```
Events:
Type     Reason     Age                   From               Message
----     ------     ----                  ----               -------
Normal   Scheduled  23m                   default-scheduler  Successfully assigned metallb-system/speaker-vdwwx to isulab123
Warning  Failed     21m (x12 over 23m)    kubelet            Error: secret "memberlist" not found
Normal   Pulled     3m10s (x95 over 23m)  kubelet            Container image "quay.io/metallb/speaker:v0.13.4" already present on machine
```
와 같이 

```
Warning  Failed     21m (x12 over 23m)    kubelet            Error: secret "memberlist" not found
```
이면 memberlist 설정이 존재하지 않는 경우입니다.

### 해결방법 
```
kubectl create secret generic -n metallb-system memberlist --from-literal=secretkey="$(openssl rand -base64 128)"
```
를 통해 memberlist 를 생성하면 됩니다.

## 8. MetalLB apply 에러
### 에러 상황 예시
```
kubectl apply -f metallb-address-pool.yaml
```

### 에러 메세지 예시
```
Name: "first-pool", Namespace: "metallb-system"
for: "./new-metallb-address-pool.yaml": error when patching "./new-metallb-address-pool.yaml": Internal error occurred: failed calling webhook "ipaddresspoolvalidationwebhook.metallb.io": failed to call webhook: Post "https://webhook-service.metallb-system.svc:443/validate-metallb-io-v1beta1-ipaddresspool?timeout=10s": dial tcp 10.104.29.170:443: connect: connection refused
```

### 해결방법 
```
kubectl delete po -n metallb-system --all
```

를 통해 metallb 를 재시작하다보면 해결됩니다
