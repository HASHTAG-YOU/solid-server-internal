# Admin
> Assam-Solid Cloud 는 Assam 서버의 계정으로 Solid Cluster 의 해당 유저의 pod 로 연결하는 모든 구조를 의미합니다.

이 문서는 Assam-Solid Cloud 를 관리하는 방법에 대해서 설명하는 문서입니다.

## Index
해당 문서의 목차는 다음과 같습니다.
[1. Setup 소개](#1.-Setup)
[2. Tool 소개](#2.-Tool)

## 1. Setup
> Setup 에 관한 자세한 내용은 [이 문서](./Kubernetes_Docs/Setup.md)를 확인해주시기 바랍니다. 

어떤 유저가 본인의 컨테이너에 접근하는 과정을 간단하게 설명하면 총 크게 2개의 단계가 존재합니다.
1. `assam.dankook.ac.kr` 서버로 `SSH` 로그인
2. Assam 서버에서 `.bashrc` 로 설정된 `assam2solid` bin 파일을 통해 본인의 pod 로 `SSH`

이 모든 설정을 자동으로 할 수 있게 해주는 툴이 있습니다.
## 2. Tool
> Tool의 이름은 없습니다만, 편의상 그냥 Tool 이라고 하겠습니다.

> Tool 의 소스코드는 [여기](https://github.com/mosl-dku/solid-server-internal/tree/main/Solid-server) 에 나와있습니다.

해당 Tool 은 크게 2개의 부분으로 동작합니다.
- Assam 을 위한 부분
- Solid Cluster 를 위한 부분

### Assam 을 위한 부분
Assam 을 위한 부분은 `assam-side` 디렉토리에서 발견하실 수 있습니다. 여기에는 크게 2개의 파일이 존재합니다
> 다른 파일들이 존재할 수 있지만, 직접적으로 툴 사용하는데는 관련이 없기에 생략합니다.

- `add_user.py` : Assam-Solid 에 새로운 계정을 추가시 사용하는 스크립트입니다.
- `del_user.py` : Assam-Solid 에서 계정을 제거할 때 사용하는 스크립트입니다.

### Assam-Solid cloud 유저 생성
다음의 방법으로 Assam-Solid cloud 에 유저를 생성할 수 있습니다.
```
sudo python3 add_user --student_id 학생이름 --plan plan_name
```
`plan_name` 은
|Plan Name|Storage Size|CPU Core Count|RAM Size|
|--|--|--|--|
|Lite|10GB|1|4GB|
|Many|10GB|8|10GB|
|Big|100GB|8|20GB|

위와같이 정리됩니다.

#### 예시 명령어
```
sudo python3 add_user.py --student_id isu-kim19 --plan lite
```
는 `isu-kim19` 라는 유저를 `lite` 스펙으로 pod 를 생성합니다.

#### 예시 출력
```
[+] Generating user : isu-kim19
Adding user `isu-kim19' to group `ssh_users' ...
Adding user isu-kim19 to group ssh_users
Done.
[+] Successfully added Assam user : isu-kim19
passwd: password expiry information changed.
[+] Set default password for isu-kim19
[+] Now generating pod...
[+] Setting default SSH setup
[+] Writing bashrc for user : isu-kim19
[+] Done writing bashrc for user : isu-kim19
[+] Finished creating user : isu-kim19
[+] isu-kim19 's port : 50001
[+] Successfully generated pod
```


#### 주의사항
계정을 생성하실 때 주의사항이 있습니다.
- 학생 이름 즉 student id 는 `.` 이 허용되지 않습니다. Ex) `isu.kim19` 의 경우 생성이 불가능합니다.
- Student id 에 `-` 는 허용됩니다. Ex) `isu-kim19` 는 가능합니다.
> 최대한 계정 생성하실 때, 특수문자 없이 생성하시는걸 추천합니다. 있다고 해도 `-` 정도 안전하게 사용할 수 있는게 확인되었습니다. 

### Assam-Solid cloud 유저 삭제
다음의 방법으로 Assam-Solid 에서 유저와 유저의 pod 를 동시에 제거할 수 있습니다. 이 작업은 다음을 자동으로 실행합니다.
> Solid API 에서 유저의 pod 를 삭제할 때, Persistent volume 과 Persistent volume claim 을 제거하는데 시간이 조금 걸립니다. 그래서 유저를 삭제할 때 생성에 비해서 시간이 걸립니다.  

1. `deluser --remove-home student_id`
2. Solid API 에게 유저의 pod 를 삭제하라고 request.

#### 예시 명령어
```
sudo python3 del_user.py isu-kim19
```
#### 예시 출력
```
[+] Deleting user from solid server... (Might take a while)
[+] Deleting user from assam server...
Looking for files to backup/remove ...
Removing files ...
Removing user `isu-kim19' ...
Warning: group `isu-kim19' has no more members.
Done.
[+] Successfully removed user from server.
```

### Solid 를 위한 부분
Solid 를 위한 부분은 `solid-side` 디렉토리에서 
- `run.py` : Assam 이 Solid 에게 Pod 를 생성하라고 지시하고, 이를 처리해주는 API 스크립트입니다.

> 해당 스크립트는 항시 돌아가야 하기에, `screen` 과 같은 명령어로 항상 백그라운드에서 실행시켜주시기 바랍니다.

> 또한 5000 포트를 사용하므로, 포트가 열려있는지, 또 접근 가능한지 확인해주시기 바랍니다.

#### 예시 실행 명령어
```
screen -dmS solidAPI python3 run.py
```
