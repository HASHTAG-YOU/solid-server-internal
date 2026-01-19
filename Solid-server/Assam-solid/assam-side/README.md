# Assam-Side
해당 문서 및 디렉토리는 Assam 서버에서 계정을 관리할 때 사용하는 디렉토리입니다.

## 개발
### 단국대학교 모바일운영체제연구실 (Mobile Operating Systems Lab)
- 유시환<seehwan.yoo@dankook.ac.kr>
- 이승균<sglee97@dankook.ac.kr>
- 박재일<32161786@dankook.ac.kr> 
- 조태규<wh2446@dankook.ac.kr>
- 김이수<isukim@dankook.ac.kr> 
- 전현성<32173954@dankook.ac.kr> 
- 조태규<wh2446@dankook.ac.kr>

## Main Files & Usage
이 디렉토리에 있는 파일들과 해당 파일들을 Assam 서버의 어떤 디렉토리에 위치 시켜야 하는지에 대한 내용을 포함하고 있습니다.

### `addSolidUser`
#### 기능
`add_user.py` 를 실행해주는 script 입니다. `/usr/bin` 디렉토리 같이 (각 `$PATH` 설정에 맞추어서) 해당 script 를 옮기시면 됩니다. 이는 명령어를 간단하게 실행시키기 위해서 제작되었습니다. 만일 고급 설정을 원하신다면 `add_user.py` 를 직접 실행시켜주시기 바랍니다.

#### 사용법
`sudo addSolidUser student_id plan "Real Name"`

plan 의 경우 
|Plan Name|Storage Size|CPU Core Count|RAM Size|
|--|--|--|--|
|lite|10GB|2|4GB|
|many|10GB|8|10GB|
|big|100GB|16|20GB|

를 확인해주시면 됩니다.

> 예시: `sudo addSolidUser mse-test lite "Mse Test"`

### `delSolidUser`

#### 기능
`del_user.py` 를 실행해주는 script 입니다. `/usr/bin` 디렉토리 같이 (각 `$PATH` 설정에 맞추어서) 해당 script 를 옮기시면 됩니다. 이는 명령어를 간단하게 실행시키기 위해서 제작되었습니다. 만일 고급 설정을 원하신다면 `del_user.py` 를 직접 실행시켜주시기 바랍니다.

#### 사용법
`sudo delSolidUser student_id`

> 예시: `sudo delSolidUser mse-test`

### `add_user.py`
#### 기능 
실제적으로 Assam 서버에 `adduser` 및 Solid 클라우드에 해당 유저를 위한 pod 를 생성하는 Python 스크립트입니다. `/etc/solid/assam-side` 디렉토리에 위치시키면 됩니다. 

이 파일은 다음의 기능을 합니다.
1. Assam 서버에 `useradd`.
2. 방금 추가된 유저의 비밀번호를 기본 비밀번호인 `M0b!leSys` 로 설정.
3. 방금 추가된 유저의 비밀번호를 expire 설정 (다음에 로그인시 비밀번호를 반드시 바꿔야하게 설정).
4. 방금 추가된 유저에게 [chfn](https://linux.die.net/man/1/chfn) 를 통해서 Real name 을 설정.
5. Solid 서버에서 돌아가는 API 서버에게 유저를 위한 Ubuntu Pod 를 생성하라고 명령.
6. `assam2sollid.cpp` 에 설정된 placeholder 를 방금 생성된 Ubuntu Pod 에 대한 정보로 채우고 이 내용을 `g++` 를 통해 컴파일.
7. 컴파일 된 binary 파일을 새로 생성된 유저의 `home` 디렉토리에 이동.
8. 새로 생성된 유저의 `.bashrc` 를 SSH 로 로그인 할 시 자동으로 assam2solid 파일을 실행하도록 변경.
9. 모든 작업 이후 결과를 보고 .

#### 사용법
```
usage: add_user.py [-h] --student_id STUDENT_ID --plan PLAN [-vs VOLUME_SIZE]
                   [-ns NFS_SERVER] [-di DOCKER_IMAGE] [-ml MEMORY_LIMIT]
                   [-cl CORE_LIMIT] [-rn REAL_NAME]

Add user into Assam-Solid server cluster.

optional arguments:
  -h, --help            show this help message and exit
  -vs VOLUME_SIZE, --volume_size VOLUME_SIZE
                        The volume size of the container. Defaults to 10Gi
  -ns NFS_SERVER, --nfs_server NFS_SERVER
                        The NFS server's ip to generate volume into.
  -di DOCKER_IMAGE, --docker_image DOCKER_IMAGE
                        The docker image to generate container with.
  -ml MEMORY_LIMIT, --memory_limit MEMORY_LIMIT
                        Memory limit of the container
  -cl CORE_LIMIT, --core_limit CORE_LIMIT
                        CPU core count limit of the container.
  -rn REAL_NAME, --real_name REAL_NAME

required arguments:
  --student_id STUDENT_ID, -si STUDENT_ID
                        The student_id to add user.
  --plan PLAN, -p PLAN  Which plan to set user as.
```
> 예시: `sudo python3 add_user --student_id mse-test --plan lite --real_name "MSE Test"`

### `del_user.py`
#### 기능 
Assam 서버에서 `deluser` 진행 후 Solid 클라우드에서 해당 유저가 사용하는 Ubuntu pod 를 삭제요청하는 Python 스크립트입니다. `/etc/solid/assam-side` 디렉토리에 위치시키시면 됩니다.

이 파일은 다음의 기능을 합니다.
> Ubuntu pod 를 삭제하기 위해서는 PV 와 PVC 둘다 지워야 하는데, 이게 시간이 조금 오래 걸리는 것으로 확인되었습니다.

1. Assam 서버에서 해당 유저의 이름을 가진 사람을 `deluser --remove-home`
2. Solid 서버에서 돌아가는 API 서버에게 유저가 사용하던 Ubuntu Pod 를 삭제하라고 명령.
3. 모든 작업 이후 결과를 보고.

#### 사용법
```
sudo python3 del_user.py student_id
```
> 예시: `sudo python3 del_user.py mse-test`

## ETC Files and Usage
### `assam2solid.cpp`
#### 기능 
유저가 Assam 서버에 SSH 로그인시 자동으로 해당 유저 소유의 Ubuntu Pod 로 SSH 를 실행하는 기능을 하도록 설정된 C++ 코드입니다.

해당 C++ 코드는 `add_user.py` 가 동작하며 해당 유저가 가진 Ubuntu Pod 에 대한 설정으로 placeholder 를 변경하고, `g++` 를 이용하여 컴파일 됩니다.

위치는 `/etc/solid/assam-side/` 디렉토리에 놓으시면 됩니다.

### `process_csv.py`
#### 기능 
`.csv` 로 저장된 학생의 목록을 일괄적으로 AssamSolid user add 를 해주는 스크립트입니다. Google form 과 같이 많은 학생들의 계정을 일괄적으로 생성하기 위해서 만들어진 스크립트입니다.

> 주의1 : 닉네임에 띄어쓰기가 들어가면 자동으로 띄어쓰기를 제거합니다.

> 주의2 : 학생의 본명에 특수문자가 들어가는 경우, 최대한 비슷한 일반 `UTF-8` 문자로 변경해서 작성하시기 바랍니다. 학생의 본명의 입력은 일반적인 영문으로 받아주시기 바랍니다.
> 

#### 사용법
```
sudo python3 process_csv.py csv_file real_name_col_index id_col_index
```

예를 들어 csv 파일에

|Index|Time|Real Name|Student School ID|Country|Username|
|--|--|--|--|--|--|
|0|2022-09-17|Isu Kim|32190984|KR|isu-test|
|1|2022-09-17|MSE Test|12341234|KR|mse-test|

와 같은 형식으로 저장이 되어있는 경우

```
sudo python3 process_csv.py test.csv 2 5
```
를 실행하는 경우
- `isu-test` 라는 유저 (실명은 `Isu Kim`)
- `mse-test` 라는 유저 (실명은 `MSE Test`)

의 유저를 생성합니다.

