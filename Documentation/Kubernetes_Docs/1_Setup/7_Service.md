# Service
이 문서는 Solid-server 에서 사용하는 Service 에 대해서 설명합니다.

## 1. Background
Solid-server 에서는 각 pod 를 생성하고 각 유저가 본인의 pod 에 접근하는 방법은 다음과 같습니다. 또한 지금까지 총 정리도 약간 포함하고 있습니다.

### 기존 설정
1. 맨 처음 이제 추가 될 유저들을 위해서 Kubernetes 의 Service 하나를 할당 `mse-ssh` 라는 이름의 service 가 돌고 있음.
2. 해당 `mse-ssh` 라는 service 의 Internal IP 를 MetalLB 를 통해 External IP 생성 및 외부와 연결

### 새로운 유저의 Pod 생성시 절차.
1. 새로운 유저를 위한 디렉토리를 NFS 서버에 생성
2. 그 유저를 위한 디렉토리를 Persistent Volume 으로 설정
3. 방금 생성된 Persistent Volume 을 Claim 할 Persistent Volume Claim 을 생성
4. 방금 생성된 Persistent Volume Claim 을 사용하는 deployment 를 생성
5. 해당 deployment 를 `mse-ssh` 라는 service 에 추가함 `kubectl patch service` 를 통해 `spec` 을 추가해서 port 와 username 을 추가함
6. 방금 생성된 port 와 를 서비스를 위해서 `mse-ssh` 를 통과해서 들어올 수 있게 됨

## 2. 초기 Service 추가
맨 처음 `mse-ssh` 라는 Service 를 추가하기 위해서는 다음의 `.yaml` 파일을 작성 후 `apply` 합니다.

```
apiVersion: v1
kind: Service
metadata:
  name: test-ubuntu
  labels:
    app: test-ubuntu
spec:
  selector:
    app: test-ubuntu
  ports:
  - name: non-user
    port: 30000
    targetPort: non-user
  type: LoadBalancer
```
를 통해 `test-ubuntu` 라는 이름의 서비스를 생성합니다. 
> Live server 의 경우 `mse-ssh` 를 사용해주세요. + Ports 의 경우 또한 일반적으로 설정을 해주시기 바랍니다. (임의로 설정해도 괜찮음)

> 위의 내용은 통합 솔루션 스크립트에 포함된 내용이니 "이런게 있다~" 정도만 생각하면 됩니다.


## 3. Service 추가
Service 에 방금 생성된 deployment 를 추가하는 명령어는 다음과 같습니다.
```
kubectl patch service test-ubuntu -p '{"spec":{"ports": [{"name": "user1", "port": 30001, "targetPort": "user1"}]}}'
```
해당 케이스의 경우, 다음의 deployment 를 service 에 추가하는 내용입니다.
- Student name: `user2`
- Port: `30003`
- targetPort: `user2` (이건 기존의 deployment 의 port name 과 맞춰줘야합니다.)

위의 케이스는 `user2`를 `30003` 포트로 설정하고, 서비스 이름은 `test-ubuntu` 로 설정하는 케이스입니다.

> 위의 내용 또한 통합 솔루션 스크립트에 포함된 내용이니 "이런게 있다~" 정도만 생각하면 됩니다.

## 4. Service 확인
방금 생성된 deployment 가 service 로 정상적으로 등록이 되어있는지 확인하는 방법은 두가지가 있습니다.
### 첫번째 방법
```
kubectl get svc
```
를 통해 `svc` 들을 확인해봅시다.
```
test-ubuntu   LoadBalancer   10.105.70.82     172.25.244.3   30001:31443/TCP,30000:30033/TCP   20m
```
와 같이, 방금 등록한 `30003:31390/TCP` 가 있는지 확인하면 됩니다. 
> 위의 의미는 `172.25.244.3` 의 `30003` 포트를 내부 pod 의 `31390` 와 연결한다는 의미입니다.

### 두번째 방법
```
kubectl edit svc test-ubuntu
```
를 통해 `test-ubuntu` service 의 설정 파일을 열 수 있습니다. 
```
- name: user2
  nodePort: 31390
  port: 30003
  protocol: TCP
  targetPort: user2
```
파일 안에 위처럼 내용이 추가되어있으면 성공적으로 연결이 된 것이라고 볼 수 있습니다.
## 5. Service 체크
방금 생성된 deployment 에 직접적으로 SSH 를 통해 접근할 수 있는지 확인해봅시다.
> 가령 방금 새로 생긴 IP 와 Port 가 `172.25.244.3`, `30001` 이라고 합시다.
```
ssh solid@172.25.244.3 -p 30001
```
를 입력해봅시다.
```
               ___     __
   _________  / (_____/  ________  ______   _____  _____
  / ___/ __ \/ / / __   / ___/ _ \/ ___| | / / _ \/ ___/
 (__  / /_/ / / / /_/  (__  /  __/ /   | |/ /  __/ /
/____/\____/_/_/\__,_ /____/\___/_/    |___/\___/_/
                                  MSE Cloud Server 

        ** For educational purpose only ** 

solid@172.25.244.3's password: 

```
이런식으로 결과가 잘 나오면 성공입니다.


## Troubleshooting
```
ssh solid@172.25.244.3 -p 30001
```
의 경우 두개의 에러가 발생할 수 있습니다.
### 1. 아예 연결 안됨
명령어를 입력할 시 일체 아무 반응 없이 그냥 빈 창만 떠있는 경우가 있습니다.

```
kubectl describe svc test-ubuntu
```
를 통해서 `test-ubuntu` 에 할당된 endpoint 를 확인해봅시다. 
```
Endpoints: <none>
```
로 나타난 경우, deployment 에서 사용되는 `.yaml` 파일과 service 에서 사용되는 `.yaml` 파일이 제대로 설정되지 않은 경우입니다. 

> deployment 에서 사용되는 `.yaml` 파일에 `app` 항목을 잘 맞춰주시면 해결됩니다.

```
kubectl get ep test-ubuntu
```
를 통해서
```
NAME          ENDPOINTS            AGE
test-ubuntu   192.168.235.151:22   26m
```
와 같이 `ENDPOINT` 가 생성되면 성공입니다.

### 2. Connection Refused
명령어를 입력하고 즉각적으로 
```
ssh: connect to host 172.25.244.3 port 30001: Connection refused
```
와 같이 나오는 경우입니다. 

위의 경우에는 해당 deployment 에서 ubuntu 이미지에서 SSH 서버는 돌고 있는지 확인해주시고, 만일 돌고 있다면 IP가 허용이 되어있는지 확인하시기 바랍니다.

```
kubectl exec -it user1-66b8577795-gswst -- service ssh restart
```
만일 IP 가 허용이 되었는데 사용이 안된다면, SSH 서버를 restart 해주시면 됩니다.
