# Network Setup - LB
Assam 서버에서 각 pod 의 SSH 서버에 접근할 수 있는 방법은 여러가지가 존재합니다. 그런 방법 중 다음의 몇가지 방법을 살펴봅시다.

1. pod 의 IP & port 를 직접 노출시켜서 Assam 에서 바로 들어올 수 있도록 하는 것
2. Kubernetes 의 ingress 기능을 사용해서 접근하는 것
3. 각 Pod 들을 하나의 Service 로 묶고, 그 Service 에 해당하는 External IP 를 Load Balancer 로 노출시켜서 접근하는 방법.

Solid-server 에서는 해당 내용에 대해서 Load Balancer 를 사용하는 것을 택했습니다. 하지만 Solid-server 는 bare metal 이며, on premise 환경이기 때문에, Load Balancer 를 기본으로 지원하지 않습니다. 따라서 [MetalLB](https://metallb.universe.tf) 를 채택했습니다. 

## 1. MetalLB 설치 이전
공식 홈페이지에 따르면, `strictARP` 설정이  `true` 로 되어있어야 MetalLB를 사용할 수 있다고 나옵니다, 기존 설정을 확인해봅시다.
```
kubectl get configmap kube-proxy -n kube-system -o yaml | grep ARP
```
를 통해 만일 
```
strictARP: false
```
로 `strictARP` 의 값이 `false` 이라면, 다음의 절차를 통해 `true` 로 바꿔줍시다.

```
kubectl edit configmap -n kube-system kube-proxy
```
를 입력하면 configmap 을 하나 띄워줍니다. 여기서 `stringARP` 설정이 `false` 이면 `true`로 수정해야합니다. 이후 저장하고 에디터를 나가줍시다.

```
configmap/kube-proxy edited
```

로 나오면 성공적으로 설정이 바뀐것입니다.

이제 다시
```
kubectl get configmap kube-proxy -n kube-system -o yaml | grep ARP
```
를 통해서
```
strictARP: true
```
인지 확인해봅시다. (만일 설정이 안되었다면, true가 되도록 다시 설정해주세요.)

## 2. MetalLB 설치
```
kubectl apply -f https://raw.githubusercontent.com/metallb/metallb/v0.13.4/config/manifests/metallb-native.yaml
```
> 버전이 달라질 수 있습니다. [공식홈페이지](https://metallb.universe.tf/installation/) 를 참고해서 설치 버전을 확인하세요. 여기 설치 과정에서는 v0.13.4 를 사용했습니다.

를 통해서 MetalLB 를 설치했습니다.

```
kubectl get pods -n metallb-system
```
를 통해서 metallb 가 잘 설정되어있는지 확인해봅시다.

```
NAME                          READY   STATUS                       RESTARTS     AGE
controller-65ff9c9848-llnkq   0/1     CrashLoopBackOff             2 (4s ago)   30s
speaker-598dt                 0/1     CreateContainerConfigError   0            30s
speaker-7g8wg                 0/1     CreateContainerConfigError   0            30s
speaker-jdjfs                 0/1     CreateContainerConfigError   0            30s
```
> MetalLB 는 각 Kubernetes 의 각 node 마다 speaker pod 를 생성합니다. 따라서 만일 2대의 물리적인 node 가 존재한다면, speaker 또한 2개가 있어야합니다.

여기서 보시면 각 speark 마다 `CreateContainerConfigError` 때문에 문제가 생겨서 `READY` 상태가 아닌것을 알 수 있습니다.

```
kubectl create secret generic -n metallb-system memberlist --from-literal=secretkey="$(openssl rand -base64 128)" -o yaml --dry-run=client > metallb-secret.yaml
kubectl apply -f metallb-secret.yaml
```
를 통해서 metallb 의 secret 를 생성해주세요. 위의 `CreateContainerConfigError` 는 `memberlist` 가 없어서 생기는 경우가 많았고, 이 경우가 아니라면 Troubleshooting 의 8번 문단을 확인해주세요.

```
kubectl get secrets -n metallb-system
```
를 통해 metallb-system 의 secret 이 어떤게 있는지 확인하면 
```
NAME                  TYPE     DATA   AGE
memberlist            Opaque   1      83s
webhook-server-cert   Opaque   0      24s
```
처럼 `memberlist` 와 `webhook-server-cert` 가 존재하면 됩니다.

```
kubectl get pods -n metallb-system
```
이제 다시 위의 명령어를 통해서 metallb 가 잘 설정되어있는지 확인해봅시다.

```
NAME                          READY   STATUS             RESTARTS      AGE
controller-65ff9c9848-llnkq   0/1     CrashLoopBackOff   5 (72s ago)   4m21s
speaker-598dt                 1/1     Running            0             4m21s
speaker-7g8wg                 1/1     Running            0             4m21s
speaker-jdjfs                 1/1     Running            0             4m21s
```

이제 Speaker 들이 정상적으로 동작하는 것을 알 수 있습니다.

만일  `controller` 가 `CrashLoopBackOff` 로 나타나는 경우
```
kubectl edit -n metallb-system  deployment/controller
```

를 통해서 
```
allowPrivilegeEscalation: false
```
를 설정 파일에서 지워주세요
> `kubectl.kubernetes.io/last-applied-configuration` 와 `securityContext` 에 있는 `allowPrivilegeEscalation` 두개를 다 지워야합니다
```
kubectl delete po -n metallb-system --all
```
를 통해서 `metallb-system` 의 pod 들을 다 지워주시면 자동으로 다시 metallb 가 시작될 예정입니다. 그렇게 되면 

```
NAME                          READY   STATUS    RESTARTS   AGE
controller-65ff9c9848-5qfds   1/1     Running   0          24s
speaker-6s782                 1/1     Running   0          24s
speaker-cf227                 1/1     Running   0          24s
speaker-p5ckn                 1/1     Running   0          24s
```
이런식으로 controller 을 포함해서 모든 Metallb 시스템이 정상적으로 동작할겁니다. 

정확히 이 상태는 controller 를 포함해 MetalLB 자체가 동작하는 상태이지, 이를 통해서 IP를 LoadBalancing 하는 파트는 현재 설정이 되지 않은 상태입니다. Load balancing 하는 파트는 다음 파트에서 언급합니다.

## 3. MetalLB 설정
Solid server 에서 사용하는 MetalLB 의 경우 설정해야할 `.yaml` 파일들이 3개 존재합니다. 
> 만약 추가적으로 커스터마이징을 필요로 하신다면, 자세한 내용은 [공식 홈페이지](https://metallb.universe.tf/configuration/) 를 확인해주시면 됩니다. 

> 해당 내용의 경우 2022년 8월 초를 기준으로 작성한 내용입니다.
- address-pool
- config
- secrets (이건 2번 단계에서 이미 자동으로 생성이 되어있는 상태입니다.)

### metallb-address-pool
> `metalb-address-pool.yaml` 이라는 이름을 꼭 적을 필요는 없습니다. 일종의 관례이고 solid-server 에 적혀있는 것이니까 이름은 편하게 적으시면 됩니다.

> Address pool 에 있어서는 Solid-server 에서 이런 저런 문제들이 많습니다. 이에 대한 내용은 별도의 문서에서 다룰 내용이니 이를 참고해주시기 바랍니다.
```
apiVersion: metallb.io/v1beta1
kind: IPAddressPool
metadata:
  name: first-pool
  namespace: metallb-system
spec:
  addresses:
  - 172.25.244.1-172.25.244.254
```
> IP Pool 에 적을 IP 주소는 임의로 부여할 수 없습니다. 어떤 IP를 부여할 수 있고 없고는 잘 생각해가면서 사용해야합니다. 

```
ip a s
```
를 활용해서, 현재 사용하는 IP 의 대역을 알아야합니다
```
3: enp0s31f6: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc fq_codel state UP group default qlen 1000
link/ether 40:8d:5c:fb:9c:40 brd ff:ff:ff:ff:ff:ff
inet 172.25.244.138/24 brd 172.25.244.255 scope global dynamic enp0s31f6
   valid_lft 689362sec preferred_lft 689362sec
inet6 fe80::428d:5cff:fefb:9c40/64 scope link 
   valid_lft forever preferred_lft forever
```
이와 같이 `172.25.244.138/24` 를 사용중이라면, 해당 범위에서 사용할 수 있는 IP pool 을 확인하는 명령어는 다음과 같습니다.
```
sipcalc 172.25.244.138/24
```
를 사용하면
```
-[ipv4 : 172.25.244.138/24] - 0

[CIDR]
Host address        - 172.25.244.138
Host address (decimal)    - 2887382154
Host address (hex)    - AC19F48A
Network address        - 172.25.244.0
Network mask        - 255.255.255.0
Network mask (bits)    - 24
Network mask (hex)    - FFFFFF00
Broadcast address    - 172.25.244.255
Cisco wildcard        - 0.0.0.255
Addresses in network    - 256
Network range        - 172.25.244.0 - 172.25.244.255
Usable range        - 172.25.244.1 - 172.25.244.254

-
```
와 같은 대역이 나옵니다.
```
Usable range        - 172.25.244.1 - 172.25.244.254
```
를 저기 있는 IP pool 에 적어주시면 됩니다. 
> 해당 IP range 에서 사용하는 IP 와 충돌이 나면 안되기에 잘 구분해가면서 적어주어야 합니다.


이후 이런식으로 IPAddressPool 을 MetalLB 를 위해 설정하고 나서는 해당 yaml 파일을 설정을 `kubectl` 에 적용해야합니다.
> 해당 range 는 말 그대로 **usable range** 입니다. 이미 어떤 장비들이 그 range 의 IP 들을 사용할 수 있습니다. 이를 피해서 잘 적어야합니다. 
```
kubectl apply -f metallb-address-pool.yaml
```
을 적용했을 때 
```
ipaddresspool.metallb.io/first-pool created
```
로 나타난다면 성공적으로 적용된 상태입니다. 이제 이를 활용할 MetalLB 설정을 config 파일을 통해서 설정해봅시다. 방금 생성한 IP pool 의 이름은 `first-pool` 로 생성했습니다.


### metalb-config.yaml
> `metalb-config.yaml` 이라는 이름을 꼭 적을 필요는 없습니다. 일종의 관례이고 solid-server 에 적혀있는 것이니까 이름은 편하게 적으시면 됩니다.
```
apiVersion: metallb.io/v1beta1
kind: L2Advertisement
metadata:
  name: example
  namespace: metallb-system
spec:
  ipAddressPools:
  - first-pool

```
위와 같은 config 파일을 통해서 방금 생성한 address-pool (`first-pool`) 을 적용할 시간입니다. 

```
kubectl apply -f metallb-config.yaml
```
를 입력하고
```
l2advertisement.metallb.io/example created
```
처럼 나오면 성공입니다. 이제 MetalLB 의 IP 설정들을 확인해봅시다.

### metallb-secret.yaml
이 내용은 다음의 명령어로 자동으로 생성되는 내용입니다.
```
kubectl create secret generic -n metallb-system memberlist --from-literal=secretkey="$(openssl rand -base64 128)" -o yaml --dry-run=client > metallb-secret.yaml
kubectl apply -f metallb-secret.yaml
```
모든 설정이 끝났으면, MetalLB 를 재시작합시다.
```
kubectl delete po -n metallb-system --all
```
를 통해서 MetalLB 의 pod 들을 다 멈추고 다시 시작합니다.
## 4. MetalLB 체크
위의 config 파일을 잘 설정하고, 이제 Load Balancer 가 잘 동작하는지 확인해봅시다.
> LoadBalancer 를 확인하기 위해서 nginx 이미지를 사용하도록 하겠습니다.
```
kubectl create deploy nginx --image=nginx
kubectl expose deploy nginx --port 80 --type LoadBalancer
```
테스팅은 `nginx` 이미지를 통해서 테스트해보겠습니다.

```
watch kubectl get svc
```
를 통해서 동작중인 deploy 들과 해당 IP들을 확인합시다.

```
Every 2.0s: kubectl get svc                                                                          isulab123: Tue Aug 30 15:23:48 2022

NAME         TYPE           CLUSTER-IP       EXTERNAL-IP   PORT(S)        AGE
kubernetes   ClusterIP      10.96.0.1        <none>        443/TCP        4d1h
nginx        LoadBalancer   10.109.250.9    <pending>     80:32376/TCP   3m5s
```
위처럼 `nginx` 에 할당된 `EXTERNAL-IP` 가 `<none>` 또는 `<pending>` 으로 나타난다면, Load balancer 의 IP 설정이 옳지 못한것이라고 볼 수 있습니다.
> 이 경우에는 `metallb-address-pool` 과 `metallb-config` 파일의 설정을 수정해주세요.

만일 
```
Every 2.0s: kubectl get svc                                                        masternode: Wed Aug 31 06:33:17 2022

NAME         TYPE           CLUSTER-IP     EXTERNAL-IP    PORT(S)        AGE
kubernetes   ClusterIP      10.96.0.1      <none>         443/TCP        21m
nginx        LoadBalancer   10.109.250.9   172.25.244.1   80:31486/TCP   6m21s
```
와 같이 nginx 에 대해서 `EXTERNAL-IP` 가 설정이 된 상태라면, 정상적으로 Load balancing 이 된 상태라고 보셔도 됩니다. 웹 브라우저에 들어가시기 전에, 해당 node 의 서버에서 port 를 열어주세요. 그리고는 웹 브라우저를 통해 외부 IP 로 접근이 가능한지 테스트 해봅시다. 

```
nginx-2      LoadBalancer   10.104.124.58   172.25.244.71    80:31307/TCP   10m
```
를 테스트 하는 경우 `http://172.25.244.71:80` 로 접근하시면 됩니다.

<img width="703" alt="Screen Shot 2022-08-30 at 5 18 57 PM" src="https://user-images.githubusercontent.com/49092508/187386912-129a1bcb-b106-4b25-9f79-d9d97a1c905e.png">

와 같이, 웹 브라우저에서 성공적으로 웹 페이지에 방문하게 되면 성공입니다. 
> 만일 실패를 했다면, MetalLB config 파일과, address-pool 파일을 수정하시면 됩니다.

> 실패 사유 중, Worker node 의 Port 설정이 잘못된 경우가 있어서 그럴 수도 있습니다. [0_Installation.md](./0_Installation.md) 를 확인해주세요.

또는
```
curl 172.25.244.1:80
```
을 통해 결과가
```
<!DOCTYPE html>
<html>
<head>
<title>Welcome to nginx!</title>
<style>
html { color-scheme: light dark; }
body { width: 35em; margin: 0 auto;
font-family: Tahoma, Verdana, Arial, sans-serif; }
</style>
</head>
<body>
<h1>Welcome to nginx!</h1>
<p>If you see this page, the nginx web server is successfully installed and
working. Further configuration is required.</p>

<p>For online documentation and support please refer to
<a href="http://nginx.org/">nginx.org</a>.<br/>
Commercial support is available at
<a href="http://nginx.com/">nginx.com</a>.</p>

<p><em>Thank you for using nginx.</em></p>
</body>
</html>

```
와 같이 나오면 성공입니다.

`nginx` 는 단순 테스트 용도로 사용한 것이기 때문에, 
```
kubectl delete svc nginx
kubectl delete deploy nginx
```
로 방금 deploy 한 `nginx` 이미지를 지울 수 있습니다.


여기까지 문제 없이 설정이 되었다면 MetalLB 또한 설정이 잘 끝난 것이라고 생각하시면 됩니다!
