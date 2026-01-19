# Assam-Solid Tool
Assam 서버와 Solid 서버 사이에서 계정을 생성하고 삭제하는 역할을 하는 스크립트들입니다.

## Directory
- [`assam-side`](./assam-side): Assam 서버에서 계정을 생성하고 Solid Cloud 에게 pod 를 생성하라는 요청을 보내는 스크립트가 있는 디렉토리입니다.
- [`solid-side`](./solid-side): Solid 서버에서의 요청을 처리하고 실제적으로 Kubernetes 클러스터에 Ubuntu Pod 를 생성하는 스크립트가 있는 디렉토리입니다.

## Dependency & Environment
해당 툴을 사용하기 위해서 필요한 라이브러리와 설치해야할 내용들입니다.
- Python3.10 에서 동작 확인했습니다.

### Assam
다음의 Python library 를 사용합니다.
- [requests](https://requests.readthedocs.io/en/latest/)

다음의 패키지를 사용합니다.
- `build-essentials`: `g++` 명령어 사용시

> `root` 권한이 필요합니다!

### Solid
다음의 Python library 를 사용합니다.
- [flask](https://flask.palletsprojects.com/en/2.2.x/)

## Conventions
- 주석 스타일 + 코드는 [PEP8](https://peps.python.org/pep-0008/) 을 따릅니다.