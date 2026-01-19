# Solid-Server Documentation
> 문서화를 하는 과정에서 검증되지 않거나  않은 내용이 존재할 수 있으므로, `main` branch 에 직접 commit 하는 것을 지양해주시기 바랍니다. 문서화 방법은 [PR 섹션](#PR)을 참고해주세요.

## Introduction
해당 문서는 국제관에서 모바일시스템공학과 학생들을 위해 운영하는 서버 클러스터(이하 solid-server)에 대한 문서입니다.

## Disclaimer
해당 문서는 solid-server 를 구축하고 또 Docker, Kubernetes 를 공부하며 작성하는 문서이기에 오류가 있을 수 있습니다. 오류를 찾게 되신다면 Issue 또는 PR 을 해주시면 감사하겠습니다.

> 해당 문서는 solid-server 의 보안 및 설정과 관련이 많기 때문에, 임의로 유출하는것은 삼가해주시면 감사하겠습니다.

## Contents
- [Background](./Background.md) - 서버와 기본적인 Background 에 대한 내용입니다.
- [Docker](./Docker.md) - 기본적인 Docker 에 대한 내용입니다.
- [Kubernetes Docs](./Kubernetes_Docks) - 서버의 Kubernetes 설정에 대한 내용입니다.
- [Solid-Server setup](setup.md) - Solid-Server 의 설정에 대한 내용입니다.
- [Performance](./Performance) - Solid 서버의 성능 측정에 대한 내용입니다.

## PR
> solid-server의 경우 서버를 유지하는 학생들이 졸업을 하기 때문에, 문서화가 중요하다고 생각됩니다. 따라서 문서화에 오류를 범하는 것을 방지하고, 문서화를 체계적으로 하는 것이 중요합니다. 조금 귀찮더라도 다음의 절차를 통해 문서화를 해주시면 감사하겠습니다.

**1줄 요약 : Documentation 은 `main` branch 에 직접 commit 하는 것을 지양해주세요**
1. Branch 중 `documentation-temp` branch 를 사용해주세요.
2. 만일 `documentation-temp` branch 가 `main` branch 에 비해서 outdated 되었다면, 꼭 꼭 꼭 sync 를 해주세요 (**만일 sync 를 하지 않은 상태로 이후에 PR 을 하면 PR 을 review 하며 merge 시 상당히 골치아파집니다!!!**)
3. 문서화를 할 내용을 `documentation-temp` branch 에 commit 후 push 해주세요.
4. Github 을 통해 **Compare & pull request** 를 해주세요.
5. PR 에 필요한 정보를 최대한 자세히 적은 이후 **Create pull request** 를 진행합니다.
6. 관리해주시는 분 (예를 들어 교수님, solid-server 총 관리자분) 이 PR 을 받아주실때까지 대기합니다.
7. 만일 기다리는 동안 추가적으로 내용이 생겼다면, 어차피 PR 을 같이 할 수 있으니 지속적으로 commit 을 하고 내용을 수정해도 괜찮습니다.

## By
- 조태규 @ https://github.com/HASHTAG-YOU
- 김이수 @ https://github.com/gooday2die

