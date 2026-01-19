# LevelDB
## Introduction
해당 문서는 Solid-server 에서 [LevelDB](https://github.com/google/leveldb) 를 통한 성능 측정입니다.

## Specs
|Plan Name|Storage Size|CPU Core Count|RAM Size|
|--|--|--|--|
|Lite|10GB NAS|1|4GB|
|Many|10GB NAS|8|10GB|
|Big|100GB NAS|8|20GB|
|Native(Master node)|1TB SSD|40|256GB|


## Result
### Build time
CMake 를 사용하여 LevelDB 를 build 하며 걸린 시간을 측정한 자료입니다.

<img width="902" alt="Screen Shot 2022-09-23 at 1 05 07 PM" src="https://user-images.githubusercontent.com/49092508/191890258-982fad81-a4c3-4853-9c1c-626ca63bef22.png">

### PUT test
LevelDB 의 `db_bench` 를 사용하여 `fillseq`, `fillrandom`, `overwrite` 이렇게 3개를 테스트 한 결과입니다.

<img width="1285" alt="Screen Shot 2022-09-23 at 1 04 43 PM" src="https://user-images.githubusercontent.com/49092508/191890235-ba613639-6e9b-4497-99da-8aee31d6ebb2.png">


