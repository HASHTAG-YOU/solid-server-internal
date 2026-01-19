# Deployments
이 문서는 Solid-server 에서 사용하는 pod 들을 deploy 하는 방법에 대해서 설명하는 문서입니다.

> Solid-server 에서 사용하는 Docker image 에 대한 설명은 `../Docker.md` 에 설명이 되어있습니다. 하지만 이 문서에서는 임의의 테스트를 위해서 `gooday2die/ubuntu_modified` 이미지를 사용하도록 하겠습니다.

## 1. YAML 설정
Pod 를 deploy 하는 방법에는 여러가지가 존재합니다. Solid-server 에서는 각 Ubuntu Docker image 를 운영하는 pod 를 deploy 하기 위해서 `.yaml` 파일을 `kubectl apply` 하는 것을 통해서 pod 를 생성합니다.

예시 `.yaml` 파일의 경우는 다음과 같습니다.

```
apiVersion: apps/v1
kind: Deployment
metadata:
  name: user1
  labels:
    app: test-ubuntu
spec:
  replicas: 1
  selector:
    matchLabels:
      app: test-ubuntu
  template:
    metadata:
      labels:
        app: test-ubuntu
    spec:
      containers:
      - name: ubuntu
        image: gooday2die/ubuntu_modified:latest
        resources:
          limits:
            memory: "2Gi"
            cpu : "2"
        securityContext:
        command: ["/bin/bash", "-c", "service ssh restart ; while true; do sleep 30; done;"]
        ports:
        - containerPort: 22
          name: user1
          protocol: TCP
      volumes:
      - name: test-ubuntu-1
        persistentVolumeClaim:
          claimName: test-ubuntu-pvc-1

```

이 파일을 `user-1.yaml` 이라고 적읍시다. 이후 다음의 명령어로 deploy 를 진행합니다.
```
kubectl apply -f user-1.yaml
```
를 입력하고
```
deployment.apps/user1 created
```
처럼 나오면 성공입니다. 이제 제대로 잘 동작중인지 확인해봅시다.
```
kubectl get pods -o wide
```
를 통해 동작중인 pod 들을 확인해봅시다.
```
NAME                       READY   STATUS    RESTARTS   AGE   IP                NODE      NOMINATED NODE   READINESS GATES
user1-6787ff85b8-jvqt5     1/1     Running   0          16s   192.168.235.142   worker1   <none>           <none>
```

`user1` 의 deploy 가 잘 진행되었음을 알 수 있습니다.  위의 `.yaml` 에 대한 설명을 진행하겠습니다.

## 2. YAML 설명
방금 설정한 `.yaml` 파일에 대한 자세한 설명입니다. 해당 내용은 Solid-server 에서 사용되는 내용이고, 이 내용에 대한 자세한 설명을 진행하도록 하겠습니다.

```
apiVersion: apps/v1
kind: Deployment
metadata:
  name: user1
  labels:
    app: test-ubuntu
```
이 부분을 통해 deployment 의 이름을 해당 `%student_id%` 으로 설정합니다. Solid server 에서는 각 학생의 id 를 deployment 의 이름으로 설정합니다. 이후 다룰 스크립트에서는 `%student_id%` 을 placeholder 로 취급하여 진행합니다.

> 예를 들어 학생 이름이 `user1` 이면, `%student_id%` 을 `user1` 로 설정하시면 됩니다.


```
spec:
replicas: 1
selector:
  matchLabels:
    app: %service_name%
template:
  metadata:
    labels:
      app: %service_name%
```
이 부분을 통해 deployment 를 replica set 으로 진행한다는 말을 합니다. 그리고 `%service_name` 을 이후 설정할 service name 으로 설정하시면 됩니다. 추후 pod deployment 와 service 간의 관계를 포함한 그림이 언급될 예정입니다.

> 예를 들어 이번 케이스의 경우 `test_ubuntu` 를 `%service_name%` 으로 설정했습니다.


```
spec:
     containers:
     - name: ubuntu
       image: gooday2die/ubuntu_modified:latest
       resources:
         limits:
           memory: %memory_size%
           cpu : %cpu_core%
       securityContext:
       command: ["/bin/bash", "-c", "service ssh restart ; while true; do sleep 30; done;"]
       ports:
       - name: %student_id%
         containerPort: 22
```
이 부분을 통해 container 의 설정을 할 수 있습니다. container 는 Docker 의 `gooday2die/ubuntu_modified:latest` 를 사용한다고 지정된 상태입니다. 

`containerPort: 22` 를 통해서 `openssh-server` 가 사용하는 22번 포트를 허용합니다. 이를 설정해주면 `%student_id%` 에 들어가는 내용과, `22`번 포트가 연결이 됩니다.

- `%memory_size%` 부분은 이 해당 pod 가 사용할 수 있는 container 의 RAM 사이즈를 설정합니다. 만일 2GB 를 설정해주고 싶다면, `%memory_size%` 대신 `2Gi` 를 적으면 됩니다.
- `%cpu_core%` 부분은 해당 pod 가 사용할 수 있는 container 의 CPU 코어의 갯수를 설정합니다. 만일 2코어를 할당하고 싶다면, `%cpu_core%` 대신 `2` 를 적으면 됩니다.
- `%student_id%` 부분은 해당 학생의 ID 를 포함하는 내용입니다. 현 문서의 경우는 `user1` 로 설정이 되어있습니다.

> 다음의 나오는 내용 중, `["while true; do sleep 30; done;"]` 가 나오는 부분이 있는데, 이게 없으면 ubuntu docker image 가 생성되고 바로 꺼집니다. 그것을 방지하기 위해서 30초마다 sleep 을 무한반복 해주는 shell script 를 계속 돌려야 합니다.

```
volumes:
- name: test-ubuntu-1
  persistentVolumeClaim:
    claimName: %pvc_name%
```
이 부분을 통해서 해당 container 의 pv 와 pvc 를 설정할 수 있습니다.
> 아까 언급한 바와 같이, 이미 생성된 PVC 를 `%pvc_name%` 에 적어놓으셔야 합니다. 이 케이스의 경우, 전 문서에서 `test-ubuntu-pvc-1` 라는 PVC를 생성했기 때문에, claimName 에 해당 PVC 를 등록했습니다.

> 이 문서는 pod 를 수동으로 deploy 할 때 사용하는 문서입니다. 이는 자동으로 스크립트를 통해서 작성되고, 각 학생들을 위한 pod 들 또한 자동으로 생성됩니다.

