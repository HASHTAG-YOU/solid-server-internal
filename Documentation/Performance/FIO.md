# Fio
## Introduction
해당 문서는 Solid-server 에서 [Fio](https://github.com/axboe/fio) 를 통한 성능 측정입니다.

## Test design
Fio 는 다음의 명령어로 실행되었습니다.
```
sudo fio --directory="./fio" --size=5GB --direct=1 --rw=randrw --bs=4k --ioengine=libaio --iodepth=256 --runtime=120 --numjobs=4 --time_based --group_reporting --name=iops-test-job --eta-newline=1 
```

> 중간에 `--size5GB` 는 그때 그때 바뀌고 나머지 조건은 다 동일하게 했습니다.


## Result
> Pod 의 경우, plan 들 중 가장 결과가 좋은 값을 가져왔습니다.
### Score graph
<img width="1308" alt="Screen Shot 2022-09-23 at 1 07 25 PM" src="https://user-images.githubusercontent.com/49092508/191890442-8d2dd8ae-b95d-41a5-8e2c-a4ab3f8e2a6b.png">

<img width="1311" alt="Screen Shot 2022-09-23 at 1 08 03 PM" src="https://user-images.githubusercontent.com/49092508/191890493-29bf99e4-ea89-4fe1-8617-423cf5ebd1ce.png">

### Stats
| Test Size | Type | IOPS - READ | IOPS - WRITE |
|-----------|-----------|-------------|--------------|
| 5GB       | Pod      | 706         | 710          |
| 5GB       | Native    | 41800       | 41800        |
| 1GB       | Big       | 880         | 782          |
| 1GB       | Native    | 40100       | 35048        |
| 128MB   | Pod      | 5823         | 5834          |
| 128MB   | Native    | 40100       | 41000        |
| 64MB   | Pod      | 8199         | 8210          |
| 64MB   | Native    | 40100       | 40100        |
| 32MB   | Pod      | 9202         | 9215          |
| 32MB   | Native    | 39200       | 39200        |
| 16MB   | Pod      | 9373         | 9384          |
| 16MB   | Native    | 38800       | 38800        |
