# Docker 
기존에 Kubernetes 의 pod 를 생성할 때 사용한 Docker image는 [wh2446/myubuntu:1.7](https://hub.docker.com/layers/myubuntu/wh2446/myubuntu/1.7/images/sha256-7e007539a3827b118c968b21af839e5900d2e0d133e0435e7507ccb45a7f34ce?context=explore) 이였습니다. 이를 바탕으로 저희가 사용하는 환경에 맞추어 조금 변경을 한 내용이라고 볼 수 있습니다.

## 링크
Docker 파일은 [Dockerfile](./Dockerfile) 을 참고하시면 됩니다.

또는 만일 원격으로 `docker pull`을 원할 시 `docker pull gooday2die/ubuntu_modified` 를 사용하시면 됩니다.

## 내용
해당 Docker 이미지는 학과 Solid-server 에 적합하게 구현이 되어있습니다.

Docker 에 대한 문서화는 [여기](https://github.com/mosl-dku/solid-server-internal/blob/main/Documentation/Docker.md) 자세하게 나와있으니, 확인해주시면 됩니다.

