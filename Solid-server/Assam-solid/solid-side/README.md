# Pod 생성 및 삭제 API
해당 문서는 Solid 교육용 클러스터에 학생들이 사용할 Ubuntu Pod를 생성해주는 프로그램에 대한 간략한 문서입니다.

## 개발
### 단국대학교 모바일운영체제연구실 (Mobile Operating Systems Lab)
- 유시환<seehwan.yoo@dankook.ac.kr>
- 이승균<sglee97@dankook.ac.kr>
- 박재일<32161786@dankook.ac.kr> 
- 조태규<wh2446@dankook.ac.kr>
- 김이수<isukim@dankook.ac.kr> 
- 전현성<32173954@dankook.ac.kr> 
- 조태규<wh2446@dankook.ac.kr>

## 파일 설명
### `run.py`

#### 기능
Solid cloud 에서 Ubuntu pod 를 생성 요청을 처리하는 API 서버를 실행하는 스크립트입니다. 이는 다음의 작업을 순차적으로 진행합니다.

1. NFS 서버에 새로운 Ubuntu pod 를 위한 디렉토리를 생성.
2. 해당 NFS 디렉토리를 사용하는 Persistent volume 을 생성.
3. 방금 생성한 Persistent volume 을 사용하는 Persistent volume claim 생성.
4. 방금 생성한 Persistent volume claim 을 사용하는 Ubuntu deployment 를 생성.
5. 해당 요청에 대한 결과를 `/var/log/solidAPI/server-log.txt` 로 저장.
6. 해당 요청에 대한 자세한 내용을 sqlite3 을 사용하여 `data.db` 파일로 저장.

#### 기본값
기본으로 다음의 설정으로 API 서버를 실행합니다.
- 0.0.0.0 으로 bind
- 5000 번 port 로 listen

#### 사용법 - 실행
`python3 run.py`

#### 사용법 - API 이용
요청은 HTTP POST 방식의 API 로 이루어집니다.

#### 1. 연결 상태 확인
- **Endpoint** : `/connection`
- **Method** : GET
-  **Response** : `json` 
> 예시 Response
> ```
 > Connection Successful!
> ```

#### 2. 유저 생성
- **Endpoint** : `/generate_user`
- **Method** : POST
- **Payload** : `json`
> 주의 1 : student_id 와 service_name 의 경우 소문자와 `-` 만 허용이 됩니다.
> 주의 2 : memory_limit 과 volume_size 의 경우 GB 단위 사용시 `Gi` 를 써주세요.

> 예시로 `mse-test` 라는 이름의 계정을 생성할 때입니다.
```json
{
	"student_id": "mse-test",
	"uuid_str": "cf5612c1-7a92-449e-8ab3-5a4404c0d9e5",
	"service_name": "mse-open",
	"volume_size": "10Gi",
	"nfs_server_ip": "172.25.244.81",
	"docker_image": "gooday2die/ubuntu_modified:latest",
	"memory_limit": "4Gi",
	"cpu_core_limit": "2"
}
```
-  **Response** : `json` 
> 성공시 response 예시
> Response Code : 200
> ```json
> {
>	"ip": "172.20.41.183",
>	"port": "50010"	
>}
>```

> 실패시 response 예시 1
> 만일 내부적으로 계정을 생성하지 못할 경우.
> Response Code: 500
> ```
> Failed to create student : mse-test
> ```
> 

> 실패시 response 예시 2
> 만일 Request json 에 잘못된 정보 또는 없는 key 가 존재하는 경우
> Response Code: 400
> ```
> Key is missing
> ```

#### 3. 유저 삭제
- **Endpoint** : `/delete_user`
- **Method** : DELETE
- **Payload** : `json`
> `mse-test` 라는 계정을 삭제하는 경우
```json
{
	"student_id": "mse-test",
	"service_name": "mse-open"
}
```
-  **Response** : `json` 
> 예시 Response
> ```
 > Successfully deleted student : mse-test
> ```

> 실패시 response 예시 1
> 만일 내부적으로 계정을 삭제하지 못할 경우.
> Response Code: 500
> ```
> Failed to create student : mse-test
> ```
> 

> 실패시 response 예시 2
> 만일 Request json 에 잘못된 정보 또는 없는 key 가 존재하는 경우
> Response Code: 400
> ```
> Key is missing
> ```
