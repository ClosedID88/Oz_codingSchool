# AI Health Web Assignment

흉부 X-Ray 이미지로 폐렴 여부를 예측하는 AI 진단 웹 서비스의 백엔드 (FastAPI + MySQL + PyTorch)

---

## 목차
- [프로젝트 과정 총 정리](#프로젝트-과정-총-정리)
  1. [Team Rule 정의](#1-team-rule-정의)
  2. [사용자 요구사항 정의](#2-사용자-요구사항-정의)
  3. [API 명세서 작성](#3-api-명세서-작성)
  4. [Git & GitHub Branch 전략 구성](#4-git--github-branch-전략-구성)
  5. [프로젝트 세팅](#5-프로젝트-세팅)
  6. [API 및 AI 워커 코드 작성 후 Branch 전략을 통한 코드 병합](#6-api-및-ai-워커-코드-작성-후-branch-전략을-통한-코드-병합)
  7. [아키텍처 설계 및 적용](#7-아키텍처-설계-및-적용)
  8. [도커 인프라 관련 파일 작성](#8-도커-인프라-관련-파일-작성)
  9. [AWS 배포](#9-aws-배포)
  10. [QA 진행](#10-qa-진행)
  - [파이널 프로젝트에 가져갈 것](#파이널-프로젝트에-가져갈-것)
- [Alembic Migration Guide](#alembic-migration-guide)

---

## 프로젝트 과정 총 정리

### 한눈에 보기

| 단계 | 진행 시기 | 진행 방식 | 결과물 |
|---|---|---|---|
| 1. Team Rule 정의 | 1일차 | 코어 타임 회의에서 팀 규칙 합의 후 문서화 | `docs/1일차_team_rules.md` |
| 2. 사용자 요구사항 정의 | 5~7일차 | 제공된 요구사항(REQ·NFR)을 읽고 API별로 대응 | 설계 문서의 요구사항 ID |
| 3. API 명세서 작성 | 5~7일차 | 공통 규칙은 회의로 결정, 상세 명세는 담당자가 작성 | `docs/5~7일차_*_설계.md` |
| 4. Branch 전략 구성 | 2일차 | `main` / `develop` / 작업 브랜치 3단계 | `docs/2일차_git_branch_전략.md` |
| 5. 프로젝트 세팅 | 3~5일차 | 템플릿 구조 분석 → DB 모델·마이그레이션 → uv 전환 | `docs/3일차`, `docs/4일차` 문서 |
| 6. 코드 작성·병합 | 5~8일차 | 공동 뼈대 → 담당 API 개인 구현 → PR·리뷰 → merge | `app/`, `worker/` |
| 7. 아키텍처 설계·적용 | 3~7일차 | 계층 구조 + AI 워커 분리 | `apis → services → repositories → models` |
| 8. 도커 인프라 | 8~9일차 | MySQL 컨테이너 → 앱 이미지·compose 작성 | `app/Dockerfile`, `docker-compose.yml` |
| 9. AWS 배포 | 9일차 | EC2 서버에 도커를 설치하고 compose로 fastapi + mysql 실행 | 배포 서버 (EC2) |
| 10. QA | 8일차 | 프론트엔드 화면에서 전체 API 시나리오 테스트 | `docs/8일차_앱_실행화면.md` |

### 팀 구성과 하루 진행 방식
- 팀장 포함 4명, 일차별 과제마다 담당 A~D를 나눠 맡음
- 매일 코어 타임(Zep)에 전날 작업 공유 → 당일 작업 협의

| 순서 | 단계 | 내용 |
|---|---|---|
| 1 | 작업 안내 | 과제 요구사항과 진행 순서를 정리한 안내 문서 공유 |
| 2 | 팀 회의 | 값 표기, 권한, 예외 처리 등 공통 결정사항 합의 |
| 3 | 설계 문서 | 공통 규칙과 API 목록을 `docs/`에 정리 |
| 4 | 공동 뼈대 | 모두가 쓰는 코드(공통 스키마, 권한 확인 함수 등)를 먼저 작성 |
| 5 | 개인 파트 | 각자 작업 브랜치에서 담당 API 구현 |
| 6 | PR과 리뷰 | `develop`으로 PR, 팀원 승인 후 병합 |
| 7 | 통합 확인 | Swagger와 프론트엔드 화면에서 전체 동작 확인 |

---

### 1. Team Rule 정의

**진행 방식**
- 1일차 회의에서 협업 규칙을 정하고 `docs/1일차_team_rules.md`로 문서화
- 팀 생활 규칙과 Git·GitHub 사용 규칙을 한 문서에 함께 정리

**정한 규칙**

| 구분 | 내용 |
|---|---|
| 코어 타임 | 매일 15:10 ~ 17:00 Zep, 전날 작업 공유와 당일 task 협의, 불참 시 사전 공유 |
| 성실한 팀 | 1일 1커밋, 11:50 전까지 전날 작업 커밋 (팀원 검토 시간 확보) |
| 배려하는 팀 | 쿠션어 사용, 차분한 대화, 비판보다 근거와 대안 제시 |
| 적극적인 팀 | 회의 중 마이크 켜고 의견 표명, 어려운 점 공유와 협력 |
| Git 규칙 | 브랜치 전략, 커밋 컨벤션, PR·리뷰, 충돌 방지 (4단계 참고) |

**규칙을 운영한 방식**
- 코어 타임 순서: 전날 작업 공유 → 막힌 점 공유 → 당일 담당과 결정사항 합의
- 회의에서 정한 결정사항은 그날 설계 문서의 "공통 규칙"·"기타 결정사항"에 바로 기록
- 참석이 어려운 날은 미리 알리고, 다음 날 문서와 PR로 내용을 따라잡음

**규칙을 문서로 정한 이유**
- 팀원마다 작업 시간과 장소가 달라 진행 상황을 공유할 기준이 필요
- 규칙이 명확해야 리뷰·병합 과정에서 충돌과 오해가 줄어듦

---

### 2. 사용자 요구사항 정의

**진행 방식**
- 이번 과제에서는 요구사항 정의서가 제공되어, 직접 작성하는 대신 읽고 분석함
- 요구사항마다 ID가 붙어 있어 설계 문서와 코드에서 같은 ID로 연결함

| 구분 | 예시 | 의미 |
|---|---|---|
| 기능 요구사항(REQ) | `REQ-USER-001` 회원가입, `REQ-PTNT-001` 환자 등록, `REQ-MDR-001` 진료기록 등록 | 사용자가 할 수 있어야 하는 기능 |
| 비기능 요구사항(NFR) | `NFR-USER-001` 토큰 재발급, `NFR-PRED-001` AI 모델 평가 기준 | 보안·성능·품질 기준 |

**기능 요구사항 전체 목록**

| 분류 | ID | 기능 |
|---|---|---|
| 회원 | REQ-USER-001 ~ 003 | 회원가입, 로그인, 로그아웃 |
| 관리자 | REQ-USER-004 ~ 005 | 회원 목록 조회, 회원 권한 변경 |
| 마이페이지 | REQ-USER-006 ~ 009 | 마이페이지 조회, 회원 정보 수정, 비밀번호 변경, 회원 탈퇴 |
| 환자 | REQ-PTNT-001 ~ 005 | 환자 등록, 목록 조회, 상세 조회, 정보 수정, 삭제 |
| 진료기록 | REQ-MDR-001 ~ 003 | 진료기록 등록, 목록 조회, 상세 조회 |
| AI 예측 | REQ-PRED-001 ~ 002 | 폐렴 예측 실행, 예측 결과 조회 |

**비기능 요구사항**

| ID | 내용 | 반영 방법 |
|---|---|---|
| NFR-USER-001 | 토큰 기반 인증, 재발급 | 액세스 토큰 30분 + 리프레시 토큰 7일(HttpOnly 쿠키) |
| NFR-USER-003 | User API 3초 이내 응답 | 필요한 컬럼만 조회, 요청마다 DB 세션을 빌려주고 반납 |
| NFR-PRED-001 | AI 모델 평가 기준 | Recall 0.90 이상 우선, Accuracy 0.80 이상은 보조 지표 |
| NFR-PRED-002 | 예측 API 3초 이내 응답 | 모델은 서버 시작 시 한 번만 로딩, 기존 결과 재사용 |

**입력값 규칙 (요구사항에서 정리)**

| 항목 | 규칙 | 실패 시 |
|---|---|---|
| 이메일 | 이메일 형식, 중복 불가 | 422 / 400 |
| 비밀번호 | 8자 이상, 대문자·소문자·숫자·특수문자 각 1개 이상 | 422 |
| 이름 | 2~20자 | 422 |
| 휴대폰 번호 | 숫자 11자리, `010`으로 시작, 중복 불가 | 422 / 400 |

**요구사항을 반영한 방법**
- 설계 문서의 API 목록 표에 요구사항 ID 열을 두어 어떤 요구사항을 구현하는 API인지 표시
- 코드 주석에도 요구사항 ID를 남겨 나중에 근거를 찾기 쉽게 함 (예: `# JWT (NFR-USER-001)`)
- 요구사항에 없는 세부 사항(값 표기, 권한 범위 등)은 팀 회의로 결정하고 설계 문서에 기록

**작성 시 유의사항**
- 기능마다 REQ-USER-001 같은 ID를 붙여, 설계 문서·코드 주석·PR·QA 시나리오에서 같은 기능을 바로 찾아 연결할 수 있게 함
- "회원가입 가능"처럼 막연하게 쓰지 않고, "성공 시 201 응답, 가입 직후 권한은 pending, 이메일 중복 시 400"처럼 확인 가능한 완료 조건으로 작성함
- 응답 시간(3초 이내), 보안(비밀번호 해시, 토큰 만료), AI 성능(Recall 0.90 이상) 같은 비기능 요구사항은 기능 목록에서 빠지기 쉬우므로 따로 정리함
- 기능별로 누가 사용할 수 있는지(관리자, 의료진, 승인 대기 회원)와 입력값 규칙, 실패 상황까지 명시해 팀원마다 권한·에러 처리가 달라지지 않게 함
- 화면(프론트엔드)의 경로·필드 이름·값 표기와 먼저 맞추고, 이번에 하지 않을 기능과 회의에서 바뀐 내용은 이유와 함께 문서로 남김

---

### 3. API 명세서 작성

**진행 방식**
- 일차별로 설계 문서를 `docs/`에 작성 (5일차 회원, 6일차 환자·진료기록, 7일차 AI 예측)
- 공통 규칙은 회의에서 결정하고, API 상세 명세는 담당자가 각자 작성
- 문서 안에 담당자를 표시해 누가 어느 부분을 맡았는지 구분

**설계 문서 구성 (5~7일차 공통)**

| 장 | 내용 |
|---|---|
| 1. 공통 규칙 | 인증, 권한, 값 표기, 에러 응답, 성능, 기타 결정사항 |
| 2. API 목록 | 요구사항 ID, 기능, 메서드, 경로 |
| 3. API 상세 명세 | 요청·응답 형식, 상태코드, 예외 상황 |

**API 목록 요약** (모든 경로 앞에 `/api/v1`)

| 분류 | API |
|---|---|
| 회원 | 회원가입, 로그인, 토큰 재발급, 로그아웃, 마이페이지 조회·수정, 비밀번호 변경, 회원 탈퇴 |
| 관리자 | 회원 목록 조회, 회원 권한 변경 |
| 환자 | 환자 등록, 목록 조회(검색), 상세 조회, 정보 수정, 삭제 |
| 진료기록 | 진료기록 등록(X-Ray 업로드), 목록 조회, 상세 조회 |
| AI 예측 | 폐렴 예측 실행, 예측 결과 목록 조회 |

**상세 명세 작성 예시 (회원가입, REQ-USER-001)**

| 항목 | 내용 |
|---|---|
| 메서드 · 경로 | `POST /users/signup` |
| 인증 · 권한 | 필요 없음 |
| 요청 (JSON) | `email`, `password`, `name`, `department`, `gender`, `phone_number` |
| 성공 응답 | 201 · `id`, `email`, `name`, `department`, `gender`, `phone_number`, `role` |
| 실패 응답 | 400 이메일·휴대폰 번호 중복 / 422 입력 형식 오류 |
| 비고 | 가입 직후 `role`은 `pending` (관리자 승인 전까지 메뉴 사용 불가) |

```json
{
  "email": "user@test.com",
  "password": "Password1!",
  "name": "홍길동",
  "department": "developer",
  "gender": "male",
  "phone_number": "01012345678"
}
```

- 모든 API를 같은 표 형식으로 작성해, 처음 보는 사람도 같은 위치에서 같은 정보를 찾을 수 있게 함
- 에러 응답 형식은 `{"detail": "에러 메시지"}`로 통일 (프론트엔드가 이 값을 그대로 알림창에 표시)

**주요 결정사항**
- API 경로·필드 이름·값 표기는 이미 완성된 프론트엔드(`static/apis.js`) 기준으로 맞춤
- 값 표기: Enum 이름은 DB 저장값 그대로 두고, 값만 프론트엔드 값으로 변경 (DB 변경 없이 API만 맞춤)
- 권한: 환자 등록·진료기록 등록은 승인된 회원(staff·admin) 중 부서가 medical team인 경우만 가능
- 상태코드 기준 통일: 400 처리 불가, 401 인증 실패, 403 권한 부족, 404 대상 없음, 422 입력 형식 오류
- 로그인 실패는 이메일·비밀번호 중 무엇이 틀렸는지 구분하지 않음 (가입된 이메일을 알아낼 수 없도록)

**일차별 기타 결정사항 (설계 문서 1.6)**

| 일차 | 항목 | 결정 |
|---|---|---|
| 6일차 | 환자 응답 항목 | 공통 `PatientResponse`를 기본으로, 다른 항목이 필요하면 담당자가 별도 스키마 작성 |
| 6일차 | X-Ray 저장 | 서버 `media/xrays/` 폴더에 저장, DB `image_url`에는 `/media/xrays/<파일명>` 형식으로 저장 |
| 6일차 | 촬영 일시 | `shooting_datetime`은 NOT NULL 유지, 프론트엔드가 보내지 않으므로 등록 시점의 현재 시각 저장 |
| 7일차 | 모델 | `SimpleCNN-Pneumonia-v1`, 클래스 0 정상 / 1 폐렴 |
| 7일차 | 판정 기준 | 임계값 0.5, 검증 데이터 없이 임의로 조정하지 않음 |
| 7일차 | 기존 결과 | 같은 진료기록·같은 모델의 결과가 있으면 추론 없이 기존 결과 반환 (상태코드 모두 200) |
| 7일차 | 결과 정렬 | 최신순 (`created_at` 내림차순), 결과가 없으면 빈 배열 `[]` |
| 7일차 | 히트맵 | 이번 과제에서는 생성 생략 |

**명세서를 작성시 유의사항**

- 모든 API를 메서드·경로, 인증·권한, 요청, 성공 응답, 실패 응답, 비고가 같은 순서로 들어간 표로 작성해, 처음 보는 팀원도 같은 위치에서 같은 정보를 찾을 수 있게 함
- 요청·응답 필드는 이름, 타입, 필수 여부를 적고 JSON 예시를 함께 넣어, 프론트엔드와 백엔드가 같은 형식을 기준으로 개발하게 함
- 상태코드 기준(400 처리 불가, 401 인증 실패, 403 권한 부족, 404 대상 없음, 422 형식 오류)과 에러 응답 형식({"detail": "메시지"})을 공통 규칙으로 먼저 정하고 모든 API에 똑같이 적용함
- 인증·권한·값 표기·파일 저장 위치처럼 여러 API에 걸치는 내용은 "공통 규칙"에 한 번만 쓰고, 각 API 명세에서는 공통 규칙을 참조해 중복과 불일치를 줄임
- 명세서는 구현 전에 확정하고, 회의에서 바뀐 결정은 "기타 결정사항"에 이유와 함께 바로 반영해, 문서와 코드가 어긋나지 않게 유지함

---

### 4. Git & GitHub Branch 전략 구성

**진행 방식**
- 2일차에 브랜치 전략과 커밋·PR 규칙을 정하고 `docs/2일차_git_branch_전략.md`로 정리

**브랜치 구조**

```
feature/기능명, fix/..., docs/...  ──PR──▶  develop  ──PR──▶  main
        (작업 브랜치)                       (개발 통합)          (배포용)
```

| 브랜치 | 역할 | 규칙 |
|---|---|---|
| `main` | 배포용 | 직접 push 금지, `develop`에서 PR로만 반영 |
| `develop` | 개발 통합 | 작업 브랜치에서 PR로만 merge |
| 작업 브랜치 | 기능·수정·문서 작업 | 기능은 `feature/`, 버그 수정은 `fix/`, 문서는 `docs/` (예: `fix/day8-logout`) |

**커밋·PR 규칙**
- 커밋 메시지: `타입: 작업 내용` (타입: `feat`, `fix`, `docs`, `style`, `refactor`, `chore`)
- PR 제목도 커밋 컨벤션을 따르고, 본문에 작업 내용과 변경 사항을 적음
- 최소 1명 이상 승인(Approve) 후 merge
- 작업 시작 전 `develop`을 pull, 같은 파일을 함께 고쳐야 하면 사전 공유

```bash
git switch develop                      # 통합 브랜치로 이동
git pull origin develop                 # 최신 코드 받기 (충돌 예방)
git switch -c feature/기능명            # 작업 브랜치 생성 후 이동
git add .                               # 커밋할 파일 선택
git commit -m "feat: 작업 내용"         # 컨벤션에 맞춘 커밋
git push origin feature/기능명          # GitHub에 올린 뒤 develop으로 PR 생성
```

**PR부터 병합까지의 흐름**

| 순서 | 누가 | 할 일 |
|---|---|---|
| 1 | 작성자 | 작업 브랜치를 push하고 `develop`으로 PR 생성 (제목은 커밋 컨벤션 형식) |
| 2 | 작성자 | 본문에 작업 내용, 변경 사항, 확인 방법(Swagger·화면 캡처) 작성 |
| 3 | 리뷰어 | 설계 문서와 맞는지, 공통 코드를 건드리지 않았는지 확인 후 코멘트 |
| 4 | 작성자 | 코멘트 반영 후 같은 브랜치에 추가 커밋 (PR에 자동 반영) |
| 5 | 리뷰어 | 1명 이상 Approve |
| 6 | 작성자 | `develop`에 merge, 다 쓴 작업 브랜치 삭제 |
| 7 | 담당자 | 일차 과제가 끝나면 `develop` → `main` PR 후 merge |

**충돌이 났을 때**

```bash
git switch feature/기능명               # 내 작업 브랜치로 이동
git pull origin develop                 # 최신 develop을 내 브랜치에 합침 → 충돌 파일 표시
# 충돌 파일에서 <<<<<<< ======= >>>>>>> 표시 부분을 관련 팀원과 함께 확인해 정리
git add 충돌난파일                      # 정리한 파일을 해결됨으로 표시
git commit -m "fix: develop 병합 충돌 해결"   # 병합 커밋 생성
git push origin feature/기능명          # PR에 자동 반영
```

**브랜치를 나눈 이유**
- 작업 중인 코드가 완성된 코드에 섞이지 않도록 분리
- `develop`에서 통합 확인 후 `main`에 반영하여 배포 코드의 안정성 유지
- PR을 거쳐 병합 전에 팀원이 코드를 검토하고, 변경 이유가 기록으로 남음

---

### 5. 프로젝트 세팅

**진행 방식**

| 일차 | 한 일 | 결과물 |
|---|---|---|
| 3일차 | 템플릿의 폴더·파일 역할과 API 처리 흐름 분석 | `docs/3일차_프로젝트_뜯어보기.md` |
| 4일차 | DB를 MySQL로 결정, ERD의 테이블 5개를 1명씩 나눠 모델 작성 → 마이그레이션 | `app/models/`, `alembic/versions/` |
| 5일차 | 패키지 관리 도구를 pip에서 uv로 전환 | `pyproject.toml`, `uv.lock` |
| 8일차 | MySQL을 도커 컨테이너로 실행 | `docker-compose.yml` |

**프로젝트 폴더 구조**

```
.
├── app/
│   ├── main.py            # 앱 시작점: 라우터 등록, static·media 연결, 모델 로딩(lifespan)
│   ├── apis/              # API 경로 정의 (users, admin, patients, medical_records, ai_analyses)
│   ├── schemas/           # 요청·응답 형식 (Pydantic)
│   ├── services/          # 비즈니스 규칙
│   ├── repositories/      # DB 조회·저장
│   ├── models/            # DB 테이블 (SQLAlchemy)
│   ├── core/              # 설정(config), DB 연결, 보안(security), 권한 의존성(dependencies)
│   ├── dev/               # 개발용 스크립트 (테스트 계정 생성)
│   └── Dockerfile         # 앱 이미지 빌드 파일
├── worker/                # AI 모델 구조 정의와 추론, 가중치 파일(models/)
├── alembic/               # 마이그레이션 파일
├── static/                # 프론트엔드 (HTML, CSS, JS)
├── docs/                  # 일차별 설계·정리 문서, 캡처 이미지
├── docker-compose.yml     # fastapi + mysql 컨테이너 설정
├── pyproject.toml         # 프로젝트 정보, 패키지 목록
└── uv.lock                # 패키지 정확한 버전 고정
```

**DB 모델과 마이그레이션 (4일차)**
- 테이블: `users`, `patients`, `medical_records`, `xray_images`, `ai_analysis_results`
- 공통 파일(Enum)을 먼저 `develop`에 올린 뒤, 테이블 1개씩 맡아 각자 브랜치에서 작성
- 모델 5개가 모인 뒤 마이그레이션 파일 1개를 만들어 DB에 적용, DB Viewer로 확인
- ERD 수정: `SET NULL` 규칙과 충돌하는 `uploader_id`를 NULL 허용으로, FK 타입을 bigint로 통일

| 테이블 | 내용 | 연결 (FK 삭제 규칙) |
|---|---|---|
| `users` | 회원 (이메일, 해시된 비밀번호, 부서, 권한) | - |
| `patients` | 환자 (이름, 나이, 성별, 연락처) | - |
| `medical_records` | 진료기록 | 환자 삭제 시 함께 삭제 (`CASCADE`) |
| `xray_images` | X-Ray 이미지 경로, 촬영 일시 | 진료기록 삭제 시 함께 삭제 (`CASCADE`), 업로더 탈퇴 시 NULL (`SET NULL`) |
| `ai_analysis_results` | 폐렴 여부, 확률, 사용 모델 | 진료기록 삭제 시 함께 삭제 (`CASCADE`) |

- 데이터의 소유 관계에 따라 삭제 규칙을 다르게 선택 (환자 기록은 환자와 함께 사라지고, 회원이 탈퇴해도 의료 기록은 남김)

**uv로 전환한 이유 (5일차)**
- `uv.lock`으로 팀원 모두 같은 버전을 설치 → "내 PC에서는 되는데" 문제 방지
- `uv sync` 한 번으로 가상환경 생성과 패키지 설치를 함께 처리
- PyTorch는 리눅스·윈도우에서 CPU 전용 버전을 받도록 설정 (GPU 버전은 용량이 너무 큼)

**환경 변수 (`.env`)**

| 이름 | 용도 |
|---|---|
| `DB_HOST`, `DB_PORT` | DB 주소와 포트 (로컬 `localhost`, 컨테이너 안에서는 `mysql`) |
| `DB_USER`, `DB_PASSWORD`, `DB_NAME` | 앱이 쓰는 DB 계정과 DB 이름 |
| `DB_ROOT_PASSWORD` | MySQL 컨테이너 관리자 비밀번호 |
| `SECRET_KEY` | JWT 서명용 비밀 키 (기본값 없음 → 없으면 서버 시작 시 에러) |

- `.env`는 `.gitignore`로 제외하고, 팀원은 `.env.example`을 복사해 각자 `.env`를 만듦
- `config.py`가 `.env`를 읽어 설정 객체로 제공하므로, 코드 수정 없이 환경만 바꿀 수 있음

**로컬 실행 방법 (도커 도입 전)**

```bash
uv sync                                                      # uv.lock 기준으로 패키지 설치
docker compose up -d mysql                                   # MySQL 컨테이너만 실행
uv run alembic upgrade head                                  # 테이블 생성
uv run python -m app.dev.create_test_user --admin            # 관리자 계정 생성 (admin@test.com)
uv run fastapi run app/main.py                               # 서버 실행 → http://127.0.0.1:8000
```

---

### 6. API 및 AI 워커 코드 작성 후 Branch 전략을 통한 코드 병합

**진행 방식**
1. 팀 회의에서 공통 결정사항 합의
2. 공동 뼈대(공통 스키마, 권한 확인 의존성 등)를 먼저 작성해 `develop`에 merge
3. 담당 A~D가 각자 작업 브랜치에서 개인 파트 구현
4. `develop`으로 PR → 팀원 리뷰·승인 → merge
5. 필요하면 공동 → 개인 → 공동 → 개인 순으로 반복

**일차별 구현 내용**

| 일차 | 구현 내용 | 나눈 방식 |
|---|---|---|
| 5일차 | 회원 API (회원가입·로그인·토큰 재발급 등) | 공통 뼈대(팀장) + API를 A~D가 나눠 구현 |
| 6일차 | 환자 관리 API 5개, 진료기록 API 3개 | 권한 의존성 뼈대 + API를 A~D가 나눠 구현 |
| 7일차 | AI 폐렴 예측 API 2개, 모델 로딩 워커 | 예측 실행·결과 조회 |
| 8일차 | 프론트엔드 연결 후 발견한 문제 수정 + AI 모델 평가 기준 | 수정 3개 + NFR-PRED-001을 1명씩 담당 |

**회원 인증 구현 (5일차)**
- 비밀번호는 bcrypt로 salt를 섞어 해시한 값만 저장, 어떤 응답에도 포함하지 않음
- 로그인 성공 시 액세스 토큰(30분)은 응답 본문으로, 리프레시 토큰(7일)은 HttpOnly 쿠키로 전달
- 두 토큰을 서로 다른 키로 서명 → 리프레시 토큰을 액세스 토큰 자리에 넣어도 통과하지 못함
- 토큰에는 최소 정보(`user_id`, 만료 시각)만 저장

```python
ACCESS_KEY = settings.SECRET_KEY                       # 액세스 토큰 서명 키
REFRESH_KEY = settings.SECRET_KEY + ":refresh"         # 리프레시 토큰은 다른 키로 서명

def _create_token(user_id: int, key: str, expires_delta: timedelta) -> str:
    payload = {
        "user_id": user_id,                            # 최소 식별 정보
        "exp": datetime.now(UTC) + expires_delta,      # 만료 시각 (지나면 검증 실패)
    }
    return jwt.encode(payload, key, algorithm="HS256") # 비밀 키로 서명

def create_access_token(user_id: int) -> str:          # 30분짜리 액세스 토큰
    return _create_token(user_id, ACCESS_KEY, timedelta(minutes=30))
```

**X-Ray 업로드 구현 (6일차)**
- 진료기록 등록은 파일과 텍스트를 함께 보내는 `multipart/form-data` 요청
- 파일명 중복을 막기 위해 UUID로 새 파일명을 만들어 `media/xrays/`에 저장, DB에는 경로만 저장
- DB 저장이 실패하면 롤백과 함께 이미 저장한 파일도 삭제 → 파일과 DB가 어긋나지 않게 함
- 환자 삭제 시 DB 데이터는 `CASCADE`로 지워지지만, 서버의 이미지 파일은 서비스 코드에서 직접 삭제

**AI 워커 (`worker/model.py`)**
- 학습된 CNN 가중치 파일(`worker/models/model_state_dict.pth`)을 서버 시작 시 한 번만 메모리에 올림 (`lifespan`)
- 전처리는 학습 당시와 동일하게 맞춤 (흑백 1채널, 128×128)
- 추론은 CPU를 오래 쓰는 동기 작업이라 `run_in_threadpool`로 실행 → 추론 중에도 다른 요청 처리 가능
- 같은 진료기록·같은 모델의 결과가 이미 있으면 다시 추론하지 않고 저장된 결과를 반환
- 평가 기준은 Recall 0.90 이상 우선 (실제 폐렴 환자를 놓치지 않는 것이 더 중요), Accuracy 0.80 이상은 보조 지표

```python
def predict(image_path):
    with Image.open(image_path) as image:
        image = image.convert("L")                          # 흑백 1채널로 변환 (학습 조건과 동일)
        x = preprocess(image).unsqueeze(0)                  # 128×128 텐서로 변환 → [1, 1, 128, 128]

    with torch.no_grad():                                   # 예측만 하므로 학습용 계산 생략
        probs = torch.softmax(model(x), dim=1)[0]           # 출력 2개를 합이 1인 확률로 변환

    pneumonia_prob = probs[1].item()                        # 1번 클래스 = 폐렴일 확률
    is_pneumonia = pneumonia_prob >= 0.5                    # 임계값 0.5 이상이면 폐렴
    confidence = pneumonia_prob if is_pneumonia else 1 - pneumonia_prob   # 최종 판정한 쪽의 확률
    return {"is_pneumonia": is_pneumonia, "confidence": confidence}

# 서비스에서는 스레드 풀에서 실행 → 추론하는 동안에도 다른 요청 처리
prediction = await run_in_threadpool(predict, image_path)
```

**충돌을 줄이기 위한 원칙**
- 공통 스키마는 수정하지 않고, 다른 항목이 필요하면 담당자가 별도 스키마 작성
- 같은 파일을 함께 수정해야 하면 사전에 공유
- 작업 시작 전 `develop`을 pull하여 최신 상태에서 시작

---

### 7. 아키텍처 설계 및 적용

**전체 구조**

```
브라우저 (static/ 프론트엔드)
      │  /api/v1/...
      ▼
FastAPI (app/)
  apis → services → repositories → models ──▶ MySQL
                │
                └──▶ worker (AI 모델 추론) ──▶ media/xrays (X-Ray 이미지 파일)
```

**계층별 역할**

| 계층 | 폴더 | 역할 |
|---|---|---|
| API | `app/apis/` | URL·HTTP 메서드 정의, 요청 받기, 응답 반환 |
| 스키마 | `app/schemas/` | 요청·응답 데이터 형식 정의와 검증 (Pydantic) |
| 서비스 | `app/services/` | 비즈니스 규칙 처리 (존재 확인, 중복 검사, 파일 저장 등) |
| 저장소 | `app/repositories/` | DB 조회·저장 실행 |
| 모델 | `app/models/` | DB 테이블 구조 정의 (SQLAlchemy) |
| 공통 | `app/core/` | 설정, DB 연결, 보안(JWT·bcrypt), 권한 의존성 |
| AI 워커 | `worker/` | 모델 로딩과 추론 |

**API 하나가 처리되는 흐름**
1. 프론트엔드가 `/api/v1/...`로 요청
2. `apis`가 요청을 받고 `Depends`로 DB 세션과 로그인 회원·권한 확인 (실패 시 401·403)
3. `schemas`로 요청 데이터 형식 검사 (실패 시 422)
4. `services`가 비즈니스 규칙 처리 (실패 시 400·404)
5. `repositories`가 DB 조회·저장
6. 응답 스키마 형식으로 JSON 반환

**권한 확인 구조 (의존성 주입)**

| 의존성 | 확인 내용 | 사용 API |
|---|---|---|
| `CurrentUser` | 토큰 검증, 회원 존재, 활성 계정 | 마이페이지 등 |
| `AdminUser` | CurrentUser + 관리자 | 회원 목록·권한 변경 |
| `StaffUser` | CurrentUser + 권한 staff·admin | 환자·진료기록 조회·수정·삭제 |
| `MedicalUser` | StaffUser + 부서 medical team | 환자 등록, 진료기록 등록 |

```python
async def get_staff_user(user: CurrentUser) -> User:    # 로그인 확인(CurrentUser)을 먼저 통과한 회원을 받음
    if user.role not in (Role.STAFF, Role.ADMIN):       # 승인되지 않은 회원(pending)이면
        raise HTTPException(status_code=403, detail="승인된 사용자만 이용할 수 있습니다")
    return user

StaffUser = Annotated[User, Depends(get_staff_user)]    # 타입 별칭으로 만들어 재사용

@router.get("/patients/{patient_id}")
async def get_patient(patient_id: int, db: DbSession, user: StaffUser):   # 매개변수에 적기만 하면 권한 확인 실행
    ...
```

- 확인 단계를 사슬처럼 연결해, API마다 필요한 수준만 골라 매개변수에 적으면 됨

**해당 설계의 근거**
- 수정 범위가 한 층으로 좁아짐 (DB 변경은 repositories, URL 변경은 apis)
- 같은 규칙·쿼리·권한 확인을 여러 API에서 재사용
- AI 추론을 `worker/`로 분리해 웹 코드와 모델 코드가 서로 영향을 덜 받음
- 새 기능은 아래 계층부터 쌓음: models → 마이그레이션 → schemas → repositories → services → apis → `main.py` 라우터 등록

---

### 8. 도커 인프라 관련 파일 작성

**진행 방식**

| 일차 | 한 일 |
|---|---|
| 8일차 | MySQL만 도커 컨테이너로 실행 (각자 PC에서 같은 버전 사용) |
| 9일차 | FastAPI 앱 이미지(`app/Dockerfile`)와 compose(fastapi + mysql) 작성 |

**작성한 파일**

| 파일 | 역할 |
|---|---|
| `app/Dockerfile` | python 3.13-slim + uv로 라이브러리 설치 후 uvicorn으로 앱 실행 |
| `app/Dockerfile.dockerignore` | `.env`, 캐시, 도커 설정, 문서, IDE 설정 등을 이미지에서 제외 (보안·경량화) |
| `docker-compose.yml` | `fastapi`, `mysql` 서비스 정의, 로컬 폴더를 `/app`에 마운트, `--reload`로 코드 수정 즉시 반영 |

**Dockerfile 핵심**

```dockerfile
# 팀 환경과 같은 파이썬 3.13
FROM python:3.13-slim
# uv 설치 (공식 이미지에서 실행 파일만 복사)
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
# 가상환경을 /app 밖에 만들고, 그 안의 명령어를 바로 실행할 수 있게 PATH에 추가
ENV UV_PROJECT_ENVIRONMENT=/opt/venv PATH="/opt/venv/bin:$PATH"
WORKDIR /app
# 패키지 목록만 먼저 복사 → 코드만 바뀌면 설치 단계는 캐시로 건너뜀
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
# 나머지 코드 복사 (.dockerignore 목록은 제외)
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

- Dockerfile과 .dockerignore는 줄 끝 주석을 지원하지 않아 주석은 줄 맨 앞에만 작성

**.dockerignore로 제외한 파일**

| 분류 | 예 | 제외 이유 |
|---|---|---|
| 환경 변수 | `.env` | 비밀번호·키가 이미지에 들어가면 이미지를 받은 누구나 볼 수 있음 |
| 캐시 | `__pycache__`, `.mypy_cache` | 실행에 필요 없고 용량만 차지 |
| 가상환경 | `.venv` | 이미지 안에서 새로 설치, 내 PC(윈도우)용이라 리눅스에서 동작하지 않음 |
| 도커 설정 | `Dockerfile`, `docker-compose.yml` | 이미지 실행에 필요 없음 |
| 문서 | `docs/`, `*.md` | 캡처 이미지가 많아 용량이 큼 |
| IDE 설정 | `.idea/`, `.vscode/` | 개인 편집기 설정 |

**주요 결정사항**
- 빌드 기준 폴더(context)가 프로젝트 루트라서 `app/.dockerignore`는 적용되지 않음 → 도커파일 전용 이름(`app/Dockerfile.dockerignore`)으로 작성
- 컨테이너끼리는 서비스 이름으로 찾으므로 앱의 `DB_HOST`를 `mysql`로 지정
- 가상환경을 `/app` 밖(`/opt/venv`)에 만들어, 로컬 폴더를 마운트해도 라이브러리가 사라지지 않게 함
- mysql이 준비된 뒤(`service_healthy`) fastapi를 시작

```bash
docker compose up --build -d                          # 이미지 빌드 + 컨테이너 실행
docker compose ps                                     # fastapi, mysql 모두 healthy인지 확인
docker compose exec fastapi alembic upgrade head      # 새 DB에 테이블 생성
docker compose down                                   # 컨테이너 중지·삭제 (DB 데이터는 볼륨에 남음)
```

---

### 9. AWS 배포 (예상)

**진행 방식**
- 8단계에서 만든 도커 파일을 그대로 활용해 AWS EC2 서버 1대에 배포
- 로컬과 같은 이미지·compose를 쓰므로 "내 PC에서는 되는데 서버에서는 안 되는" 문제를 줄임

**배포 구조**

```
사용자 브라우저
      │  http://<EC2 퍼블릭 IP>:8000
      ▼
AWS EC2 (Ubuntu)
  └─ Docker Compose
       ├─ fastapi 컨테이너 (app/Dockerfile 이미지)
       └─ mysql 컨테이너 (mysql:8.0, 데이터는 도커 볼륨에 저장)
```

**진행 순서**

| 순서 | 할 일 | 내용 |
|---|---|---|
| 1 | EC2 인스턴스 생성 | Ubuntu, 키 페어(.pem) 발급 |
| 2 | 보안 그룹 설정 | 22(SSH)는 팀원 IP만, 8000(앱)은 전체 허용, 3306(DB)은 외부에 열지 않음 |
| 3 | 탄력적 IP 연결 | 서버를 껐다 켜도 접속 주소가 바뀌지 않도록 고정 |
| 4 | 서버 접속 후 도커 설치 | Docker Engine, Docker Compose 설치 |
| 5 | 코드 받기 | `main` 브랜치를 clone |
| 6 | `.env` 작성 | 저장소에 없으므로 서버에서 직접 작성, `SECRET_KEY`는 새로 만든 긴 랜덤 값 사용 |
| 7 | 실행 | compose로 빌드·실행 후 마이그레이션 |
| 8 | 확인 | 브라우저에서 접속해 로그인·환자 등록·AI 예측까지 동작 확인 |

```bash
# 내 PC에서 서버 접속 (-i: 키 파일 지정)
ssh -i 키파일.pem ubuntu@<EC2 퍼블릭 IP>

# 서버에서 코드 받기 (배포는 main 브랜치 기준)
git clone -b main https://github.com/ClosedID88/Oz_codingSchool.git
cd Oz_codingSchool

# .env 작성 (.env.example을 복사한 뒤 값 수정)
cp .env.example .env
nano .env

# 이미지 빌드 + 컨테이너 실행 (-d: 백그라운드)
docker compose up --build -d

# 새 DB에 테이블 생성
docker compose exec fastapi alembic upgrade head

# 관리자 계정 생성
docker compose exec fastapi python -m app.dev.create_test_user --admin
```

**로컬 개발과 배포 환경의 차이**

| 항목 | 로컬 개발 | 배포 서버 |
|---|---|---|
| 코드 반영 | 저장하면 `--reload`로 즉시 반영 | `main`에 병합된 코드를 `git pull`로 받아서 반영 |
| DB 포트 | DB 툴로 보려고 3306 사용 | 보안 그룹에서 3306을 막아 외부 접근 차단 |
| `.env` | 예시 값 사용 | 서버 전용 비밀번호·`SECRET_KEY` 사용 |
| 배포 기준 | 작업 브랜치·`develop` | `main` 브랜치만 |

**코드 수정 후 다시 배포할 때**

```bash
git pull origin main                                  # main에 병합된 최신 코드 받기
docker compose up --build -d                          # 바뀐 코드로 이미지 다시 빌드 후 재시작
docker compose exec fastapi alembic upgrade head      # 모델이 바뀌었으면 DB에도 반영
```

**배포하며 신경 쓴 점**
- `main` 직접 push 금지 규칙 덕분에, 배포 서버에는 리뷰를 거친 코드만 올라감
- 보안 그룹에서 DB 포트(3306)를 열지 않아 외부에서 DB에 직접 접속하는 공격을 차단
- `.env`는 저장소에도 이미지에도 넣지 않고 서버에서만 관리
- 사용하지 않을 때는 인스턴스를 중지해 요금 관리 (탄력적 IP는 연결해 두어야 추가 요금이 없음)

---

### 10. QA 진행

**진행 방식**
- 8일차에 프론트엔드 화면에서 전체 API를 실제 사용 순서대로 테스트
- 각 단계를 캡처해 `docs/test_screenshot/`에 저장하고 `docs/8일차_앱_실행화면.md`에 정리
- 개발자 도구 Network 탭으로 요청 순서와 상태코드를 함께 확인

**테스트 시나리오 (21단계)**

| 구분 | 확인한 내용 |
|---|---|
| 회원 | 회원가입, 승인 대기 상태 로그인, 로그아웃, 잘못된 비밀번호(401) |
| 관리자 | 회원 목록, 부서·이름 검색, 권한 변경 |
| 환자 | 등록(개발팀 계정은 403), 이름·성별·나이 검색, 상세, 수정, 삭제 |
| 진료기록 | X-Ray 업로드 등록, 상세 조회 |
| AI 예측 | 예측 실행, 결과 조회 |
| 마이페이지 | 정보 수정, 규칙 위반 비밀번호(422), 비밀번호 변경 |
| 토큰 | 액세스 토큰 손상 시 `patients 401 → refresh 200 → patients 200` |
| 탈퇴 | 회원 탈퇴 후 로그인 화면 이동, 반복 요청 없음 |

**QA에서 발견해 고친 문제**
- 회원 탈퇴 직후 logout 401 → refresh 401이 끝없이 반복되며 화면이 멈춤
  - 원인: 로그아웃 API가 로그인 확인을 해서, 이미 탈퇴한 회원은 401 → 프론트엔드가 재발급 시도 → 실패 → 다시 로그아웃 호출
  - 해결: 로그아웃은 쿠키 삭제만 하므로 로그인 확인을 제거 (`fix/day8-logout`)
- 이 밖에 프론트엔드 연결 중 발견한 수정 사항을 1명씩 맡아 `fix/` 브랜치로 수정 후 병합

**QA로 배운 점**
- Swagger 단독 테스트에서는 보이지 않던 문제가 프론트엔드와 연결하자 드러남
- 백엔드 응답은 프론트엔드가 실제로 사용하는 필드와 동작을 기준으로 맞춰야 함

---

### 파이널 프로젝트에 가져갈 것

| 단계 | 이번 프로젝트 | 파이널 프로젝트에서 |
|---|---|---|
| 요구사항 | 제공된 요구사항을 읽고 반영 | 요구사항 정의서를 직접 작성 (ID, 완료 조건, 비기능 요구사항 포함) |
| 명세서 | 일차별로 나눠 작성 | 개발 시작 전에 전체 API 명세를 한 번에 확정 |
| 일정 | 일차별 과제 단위로 진행 | 10단계를 기준으로 전체 일정표를 먼저 세우고 단계별 마감일 관리 |
| 역할 분담 | 일차마다 A~D 분배 | 계층 구조와 공통 코드를 먼저 정한 뒤 기능별로 분배 |
| 인프라 | 개발 후반에 도커 도입 | 프로젝트 세팅 단계부터 도커로 같은 실행 환경 사용 |
| QA | 개발 마지막에 전체 테스트 | 기능을 merge할 때마다 화면 테스트, 시나리오 표를 미리 작성 |

- 결정사항은 말로 끝내지 않고 문서로 남겨야 팀원 간 해석 차이가 생기지 않음
- 리뷰를 거치며 다른 사람의 코드를 읽는 과정 자체가 학습이 됨

---

## Alembic Migration Guide

이 프로젝트는 데이터베이스 마이그레이션을 위해 Alembic을 사용합니다.

### 1. 마이그레이션 파일 생성 (자동 생성)
모델(`app/models/`)이 변경된 경우 다음 명령어를 실행하여 마이그레이션 파일을 생성합니다.
```bash
uv run alembic revision --autogenerate -m "변경 내용 설명"
```

### 2. 데이터베이스에 반영
생성된 마이그레이션을 데이터베이스에 적용하려면 다음 명령어를 실행합니다.
```bash
uv run alembic upgrade head
```

### 3. 이전 상태로 되돌리기 (Rollback)
마지막 마이그레이션을 취소하려면 다음 명령어를 실행합니다.
```bash
uv run alembic downgrade -1
```
