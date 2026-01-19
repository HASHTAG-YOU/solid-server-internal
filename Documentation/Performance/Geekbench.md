# Geekbench
## Introduction
해당 문서는 Solid-server 에서 [Geekbench5](https://www.geekbench.com) 를 통한 성능 측정입니다.

## Specs
|Plan Name|Storage Size|CPU Core Count|RAM Size|
|--|--|--|--|
|Lite|10GB NAS|1|4GB|
|Many|10GB NAS|8|10GB|
|Big|100GB NAS|8|20GB|
|Native(Master node)|1TB SSD|40|256GB|


## Result
### Score graph
<img width="1025" alt="Screen Shot 2022-09-23 at 12 55 08 PM" src="https://user-images.githubusercontent.com/49092508/191889460-168039a0-6d1c-4715-a4be-04c21ca33231.png">

### Execution time
|Plan Name|Time|
|--|--|
|Lite|Crashed (>17.7824s)|
|Many|12m 59s|
|Big|5m 55s|
|Native(Master node)|3m 13s|
