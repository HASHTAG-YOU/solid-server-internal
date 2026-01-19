# Cheatsheet
Kubernetes 를 사용하며 자주 사용하는 명령어에 대한 정리입니다.

## Kubelet 관련
### kubelet 프로세스
```
sudo systemctl status kubelet
```
또는
```
sudo journalctl status kubelet
```
로 `kubelet` 프로세스의 상태를 확인할 수 있습니다.

## Kubeadm 관련
### kubeadm 초기화
```
kubeadm reset
```
확실한 초기화를 위해서는
`~/.kube` 또한 `rm -rf` 해줘야 합니다.

### kubeadm 시작
```
kubeadm init
```

## Pod 관련
### Pod 상태 설명
```
kubectl describe pod pod-name
```
만일 pod 가 Error 발생시 뭐가 잘못 돌아가는지를 확인할 수 있습니다.
