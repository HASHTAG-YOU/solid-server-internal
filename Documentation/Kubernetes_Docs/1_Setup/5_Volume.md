# Volume
이 문서는 Kubernetes 에서 사용하는 Persistent volume 과 Persistent volume claim 에 대한 설명을 담고있습니다. 

## Volume
Volume 이라는 것은 Kubernetes 의 각 pod 에서 데이터를 저장하는 공간입니다. Volume 의 종류는 여러가지가 존재할 수 있는데, Solid-server 에서 각 유저들의 pod 에 들어가는 Ubuntu 이미지의 정보를 저장하기 위해서 Persistent volume 과, 이를 사용하는 Persistent volume claim 이렇게 두개를 사용합니다.

## Persistent Volume  (PV)
Persistent volume 은 관리자에 의해서 생성된 Volume 을 의미합니다. 이는 실제적인 데이터를 저장하는 곳과 관련이 있습니다. 여러가지 방법이 있을 수 있지만, Solid-server 에서는 PV 로 NFS 서버의 디렉토리를 사용하고 있습니다.
> NFS 서버는 현재 NAS 서버의 NFS 기능을 사용하고 있습니다.

```
apiVersion: v1
kind: PersistentVolume
metadata:
  name: test-ubuntu-pv-1
  annotations:
spec:
  capacity:
    storage: 15Gi
  persistentVolumeReclaimPolicy: Retain
  accessModes:
  - ReadWriteOnce
  nfs:
    server: 172.25.244.138
    path: /mnt/nfs_client/test_ubuntu_1 
```

PV 는 위와 같은 yaml 파일을 통해 생성될 수 있습니다. 
> 위의 경우는 저장 공간의 위치를 NFS 서버의 특정 디렉토리로 정해놓은 상태입니다.

위를 `test-pv.yaml` 이라는 파일로 저장한 이후,
```
kubectl apply -f test-pv.yaml
```
을 실행시 정상적으로 PV 가 생성됩니다. 
> 이 PV 는 생성이 된 상태이지 아직 이를 활용하거나, 이를 요청한 Pod 가 존재하지 않기에 대기하는 상태라고 생각하시면 됩니다.

```
kubectl get pv
```

를 통해서 pv 의 상태를 확인하면
```
NAME               CAPACITY   ACCESS MODES   RECLAIM POLICY   STATUS      CLAIM   STORAGECLASS   REASON   AGE
test-ubuntu-pv-1   15Gi       RWO            Retain           Available                                   89s
```
처럼 직접적으로 `test-ubuntu-pv-1` 가 생겼음을 말해줍니다. 이제, 지금 생성된 PV 를 PV claim 즉 PVC 를 통해서 사용할 수 있습니다.

## Persistent Volume Claim (PVC)
Persistent Volume Claim 는 사용자가 PV를 사용하고 싶어서 PV 에 요청을 하는 것을 의미합니다. 따라서 PV 가 생성 된 이후, PVC를 통해 생성된 PV 를 사용할 수 있게 됩니다.

```
kind: PersistentVolumeClaim
apiVersion: v1
metadata:
  name: test-ubuntu-pvc-1
spec:
  volumeName: test-ubuntu-pv1
  accessModes:
  - ReadWriteOnce
  resources:
    requests:
      storage: 15Gi
```
와 같이 PV를 생성했습니다.
```
kubectl get pvc
```
를 통해 모든 PVC 를 확인하면 다음과 같이 나옵니다.
```
NAME                STATUS    VOLUME            CAPACITY   ACCESS MODES   STORAGECLASS   AGE
test-ubuntu-pvc-1   Pending   test-ubuntu-pv1   0                                        62s
```
처럼 PVC 가 `test-ubuntu-pvc-1` 가 생성된 상태입니다. 이에 `VOLUME` 은 `test-ubuntu-pv1` 에 연결이 되있는 것을 알 수 있습니다.

이를 통해 PV와 PVC 를 만들 수 있습니다. 이로 각 Pod 가 deploy 된 이후 데이터를 저장할 수 있는 volume 을 선언했습니다.
