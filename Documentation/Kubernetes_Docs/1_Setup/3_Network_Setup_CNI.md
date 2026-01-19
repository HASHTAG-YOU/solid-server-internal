# Network Setup - CNI
Kubernetes cluster 에서 사용하는 네트워크 셋업(CNI) 대한 문서입니다. 각 Container 끼리 네트워크를 연결하기 위해서는 Container Network Interface (CNI) 라는 프로그램이 있어야 합니다. 저희 solid-server 에서는 CNI로 Calico 를 채택했습니다. (다른 옵션들도 존재하지만, Calico 의 경우 On premise 환경에서 50개의 node 미만에서 잘 동작한다는 내용이 있기 때문에 채택했습니다.)

## 1. Checking
```
kubectl get pods -n kube-system
```
를 Master node 에서 실행해주세요. 

> 여기까지 왔다는건, 앞으로 `kubectl` 명령어 실행시 문제가 없다고 가정하겠습니다.

```
NAME                                READY   STATUS              RESTARTS   AGE
coredns-565d847f94-lwkqx            0/1     ContainerCreating   0          9m5s
coredns-565d847f94-r89gh            0/1     ContainerCreating   0          9m5s
etcd-labisu123                      1/1     Running             3          9m9s
kube-apiserver-labisu123            1/1     Running             175        9m9s
kube-controller-manager-labisu123   1/1     Running             4          9m9s
kube-proxy-cp2jw                    1/1     Running             0          4m25s
kube-proxy-cz8mr                    1/1     Running             0          9m5s
kube-scheduler-labisu123            1/1     Running             4          9m9s
```

이 명령어를 통해서 `kube-system` 의 namespace 안에 있는 모든 pod 들에 대한 정보를 확인합니다. 하지만 위에 보면

```
NAME                                READY   STATUS              RESTARTS   AGE
coredns-565d847f94-lwkqx            0/1     ContainerCreating   0          9m5s
coredns-565d847f94-r89gh            0/1     ContainerCreating   0          9m5s
```

이 두개의 (`coredns`) 의 경우 `ContainerCreating`  (경우에 따라서는 `Pending` 도 있음) 으로 나타나는 것을 볼 수 있습니다.

이제 이 DNS 관리를 Calico network policy 를 통해서 관리할 예정입니다. ([여기](https://projectcalico.docs.tigera.io/getting-started/kubernetes/self-managed-onprem/onpremises)가 Calico 홈페이지입니다)


## 2. Installing Calico
Calico 를 설치하도록 하겠습니다. Calico 는 포트 `179`번 포트를 통해서 통신을 합니다. 따라서 해당 포트를 열어주도록 합시다. (Worker node 와 Master node 모두 다 179번 포트가 열려있어야 합니다.)

> 2_Setup.md  에서 언급 한 내용 처럼, 포트 6443과 179번 모두 반드시 반드시 반드시 열려있는 상태여야 합니다. (삽질 6시간 끝에 알게 된 결과...)

```
sudo firewall-cmd --add-port=179/tcp --permanent
sudo firewall-cmd --add-port=6443/tcp --permanent
sudo iptables -I INPUT 1 -p udp --dport 179 -j ACCEPT
sudo iptables -I INPUT 1 -p udp --dport 6443 -j ACCEPT
sudo ufw allow 179/tcp
sudo ufw allow 6443/tcp
sudo firewall-cmd --reload
```
(`firewalld`, `iptables`, `ufw` 상관 없이 다 괜찮으니 `179/tcp`와 `6443/tcp` 를 추가적으로 영구적으로 열어주면 됩니다. 만일 안된다면 전부 사용해서 열어주세요)

```
curl https://docs.projectcalico.org/manifests/calico.yaml -O
```

를 통해서 `calico.yml` 파일을 다운받아주세요.

이를 다운받고 나서는 `kubectl` 을 통해서 `apply` 를 해야합니다. 

```
kubectl apply -f calico.yaml
```

> 만일 물리적인 서버에 랜선이 두개 꼽혀있는 서버의 경우(IP가 두개 할당 된 경우), 이 방법을 하기 전 `calico.yaml` 파일을 수정해야합니다. 이 내용은 [Troubleshooting.md](../Troubleshooting.md) 파일을 참고해주세요. (조태규 선배님이 자세히 적어놓으실 예정입니다.)

> 여기 내용은 기본적인 설정으로 `calico.yaml` 을 일반적인 상태로 사용할 수 있을 때의 상황을 가정하고 진행합니다.

이를 실행시키고 다음의 명령어를 입력해주세요.

```
kubectl get pods -n kube-system
```
이를 통해 pod 들이 잘 도는지 아닌지를 확인할 수 있습니다. Calico 를 통해 관리되는 node 들은 각각 하나의 pod 취급이 됩니다. 이는 kube-system namespace 밑에 할당되게 되며, 이런 node 들은 `calico-node-12345` 와 같은 형식으로 저장이 됩니다.

예시의 경우 다음과 같습니다.
```
NAME                                       READY   STATUS    RESTARTS      AGE
calico-kube-controllers-7bdf4bf59d-jp7lr   1/1     Running   0             29m
calico-node-f9dz7                          1/1     Running   0             35m
calico-node-m6rdb                          1/1     Running   0             27m
coredns-565d847f94-trf57                   1/1     Running   0             29m
coredns-565d847f94-wnz6w                   1/1     Running   0             29m
...
```

위의 경우 `calico-node-f9dz7` 와 `calico-node-m6rdb` 모두 정상적으로 동작하는 모습을 볼 수 있습니다.

> 반드시 모든 worker node 와 master node 다 179번 포트가 열려있어야 합니다!!
> 만일 `STATUS` 가 `Running` 이 아니라, `Pending` 또는 `Init:Error`, `Init:CrashLoopBackOff` 로 설정이 된 경우 뭔가 잘못 돌아가는 것이라고 생각해도 됩니다.


## 3. Installing `calicoctl`

이제 Calico 가 설치 된 상태인데, 이를 접근하고 관리하는 방법은 두가지가 존재합니다.

1. `calicoctl` 로 직접 명령
2. `kubectl calico -h` 로 kubectl 의 plugin 으로 실행 (solid-server 는 이 방식을 택했습니다.)

> 설치 방법은 모두 [여기](https://projectcalico.docs.tigera.io/maintenance/clis/calicoctl/install) 에서 확인할 수 있으니, 1. 의 옵션이 필요한 경우는 저 링크를 확인해주세요.

> 이 글에서는 2의 방법으로 진행합니다.

```
curl -L https://github.com/projectcalico/calico/releases/download/v3.24.0/calicoctl-linux-amd64 -o kubectl-calico
chmod +x kubectl-calico
```
를 통해 `kubectl-calico` 를 다운받습니다. 이후 이 파일을 실행 가능하게 `chmod` 해야합니다. 이제 이 `kubectl-calico` 다운받은걸, `$PATH` 디렉토리에 넣어야합니다. 

```
echo $PATH
```
를 통해 `$PATH` 중 아무곳이나 넣어도 되는 것 같아보입니다(100% 확실치는 않은데 암튼), 따라서 `/usr/bin` 디렉토리에 넣어보겠습니다.

```
sudo mv kubectl-calico /usr/bin
```
에 넣어봅시다. 

```
kubectl calico -h
```
정상적으로 설치가 되었다면 위의 명령어를 사용하면

```
Usage:
kubectl-calico [options] <command> [<args>...]

  create       Create a resource by file, directory or stdin.
  replace      Replace a resource by file, directory or stdin.
  ...
Description:
   The calico kubectl plugin is used to manage Calico network and security
   policy, to view and manage endpoint configuration, and to manage a Calico
   node instance.

   See 'kubectl-calico <command> --help' to read about a specific subcommand.
```
이런식으로 나옵니다. 이제 calico를 설치했고, `kubectl calico -h` 를 통해 calico 를 관리할 수 있습니다.

이제 calico 를 통해 연결된 node 들의 상태를 확인해봅시다.
```
sudo kubectl calico node status
```
를 통해 연결된 node 들의 IP 와 연결 상태를 확인할 수 있습니다.

```
Calico process is running.

IPv4 BGP status
+---------------+-------------------+-------+----------+-------------+
| PEER ADDRESS  |     PEER TYPE     | STATE |  SINCE   |    INFO     |
+---------------+-------------------+-------+----------+-------------+
| 172.25.244.71 | node-to-node mesh | up    | 07:27:50 | Established |
+---------------+-------------------+-------+----------+-------------+

IPv6 BGP status
No IPv6 peers found.

```
처럼 IP가 `Established` 상태가 되었다면 모든게 잘 설정이 된 상태입니다.

이번 문서를 통해서 각 node 들과 pod 들 사이의 통신을 담당하는 Container Network Interface (CNI) 인 Calico 를 설정하였습니다. CNI 를 설치하므로써, 각 container 들에 있어서 network interface 를 제공할 수 있게 됩니다. 