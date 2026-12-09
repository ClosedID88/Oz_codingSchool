# 5일차 User API 설계

## 목차
1. [공통 규칙](#1-공통-규칙)
2. [API 목록](#2-api-목록)
3. [API 상세 명세](#3-api-상세-명세)

---

## 1. 공통 규칙

### 1.1 인증 / 인가

| 항목 | 규칙 |
|---|---|
| 로그인 성공 시 | Access Token은 응답 JSON으로, Refresh Token은 **HttpOnly 쿠키**로 전달 |
| Access Token 만료 | 30분 |
| Refresh Token 만료 | 7일 (만료 시 재로그인) |
| 토큰 페이로드 | 최소 식별 정보 `user_id`만 저장 (+ 만료 시각 `exp`) |
| 인증이 필요한 요청 | 헤더 `Authorization: Bearer <access_token>` |

### 1.2 권한

| 권한 | 값 | 접근 가능 범위 |
|---|---|---|
| 대기자 | `pending` | 마이페이지(`/users/me` 관련)만 |
| 스태프 | `staff` | 흉부 X-ray 관련 읽기·쓰기·수정 |
| 어드민 | `admin` | 모든 데이터 + 회원 관리(`/admin/users`) |

- 회원가입 직후 기본 권한은 `pending`, 계정 활성화(`is_active`)는 `true`

### 1.3 값 표기 (부서 · 성별 · 권한)

API 요청·응답 값은 프론트엔드(`static/`)가 보내는 값을 기준으로 하고, DB에는 4일차 값을 그대로 저장함

| 항목 | API 값 (enum 값) | DB 저장 값 (enum 이름) |
|---|---|---|
| 부서 | `developer`, `medical team`, `researcher` | `DEV`, `MEDICAL`, `RESEARCH` |
| 성별 | `male`, `female` | `M`, `F` |
| 권한 | `pending`, `staff`, `admin` | `PENDING`, `STAFF`, `ADMIN` |

- `app/models/enums.py`에서 **이름은 그대로 두고 값만** API 값으로 변경 (예: `DEV = "developer"`)
- SQLAlchemy는 DB에 enum의 **이름**을 저장하므로 DB와 마이그레이션은 변경 없음
- `app/models/patient.py`의 `gender`는 값을 저장하도록 되어 있어(`values_callable`) 이 설정을 제거해 이름을 저장하도록 맞춤

### 1.4 입력값 검증

| 항목 | 규칙 | 실패 시 |
|---|---|---|
| 이메일 | 이메일 형식, 중복 불가 | 422 / 400 |
| 비밀번호 | 8자 이상(최대 길이 제한 없음), 대문자·소문자·숫자·특수문자 각 1개 이상 | 422 |
| 이름 | 2~20자 | 422 |
| 휴대폰 번호 | 숫자만 11자리, `010`으로 시작, 중복 불가 | 422 / 400 |

- 비밀번호 규칙은 프론트엔드 안내 문구("대소문자, 특수문자, 숫자를 각 1개씩 포함한 8자리 이상")를 따름
- 비밀번호는 암호화(해시)해서 `hashed_password`에만 저장하고, **어떤 응답에도 포함하지 않음**

### 1.5 에러 응답

| 상태코드 | 의미 | 예 |
|---|---|---|
| 400 | 요청은 맞지만 처리 불가 | 기존 비밀번호 불일치, 이미 가입된 이메일·휴대폰 번호, 본인 권한 변경 |
| 401 | 인증 실패 | 토큰 없음·만료, 로그인 실패 |
| 403 | 권한 부족 | 스태프가 관리자 API 호출 |
| 404 | 대상 없음 | 권한을 바꿀 회원이 없음 |
| 422 | 입력 형식 오류 | 비밀번호 규칙 위반 |

- 형식: `{"detail": "에러 메시지"}`
- 로그인 실패는 이메일·비밀번호 중 무엇이 틀렸는지 구분하지 않고 같은 메시지로 응답 (가입된 이메일을 알아낼 수 없도록)

### 1.6 성능

- 모든 User API는 3초 이내에 응답 (NFR-USER-003)

---

## 2. API 목록

경로 앞에 공통으로 `/api/v1`이 붙음 (예: `/api/v1/users/signup`)

| 요구사항 | 기능 | 메서드 | 경로 | 인증 | 권한 |
|---|---|---|---|---|---|
| REQ-USER-001 | 회원가입 | POST | `/users/signup` | ❌ | - |
| REQ-USER-002 | 로그인 | POST | `/users/login` | ❌ | - |
| NFR-USER-001 | 토큰 재발급 | POST | `/users/refresh` | 쿠키 | - |
| REQ-USER-003 | 로그아웃 | POST | `/users/logout` | ❌ | - |
| REQ-USER-004 | 회원 목록 조회 | GET | `/admin/users` | ✅ | admin |
| REQ-USER-005 | 회원 권한 변경 | PATCH | `/admin/users/role` | ✅ | admin |
| REQ-USER-006 | 마이페이지 조회 | GET | `/users/me` | ✅ | 전체 |
| REQ-USER-007 | 회원 정보 수정 | PATCH | `/users/me` | ✅ | 전체 |
| REQ-USER-008 | 비밀번호 변경 | PATCH | `/users/me/password` | ✅ | 전체 |
| REQ-USER-009 | 회원 탈퇴 | DELETE | `/users/me` | ✅ | 전체 |

- 경로와 값 이름은 프론트엔드(`static/apis.js`, `static/pages.js`)가 호출하는 형태와 동일하게 맞춤

---

## 3. API 상세 명세

### 3.1 회원가입 (REQ-USER-001)

| 항목 | 내용 |
|---|---|
| 메서드 · 경로 | `POST /users/signup` |
| 인증 · 권한 | 필요 없음 |
| 요청 (JSON) | `email`, `password`, `name`, `department`, `gender`, `phone_number` |
| 성공 응답 | **201** · `id`, `email`, `name`, `department`, `gender`, `phone_number`, `role` |
| 실패 응답 | 400 이메일·휴대폰 번호 중복 / 422 입력 형식 오류 |
| 비고 | 가입 직후 `role`은 `pending` |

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

### 3.2 로그인 (REQ-USER-002)

| 항목 | 내용 |
|---|---|
| 메서드 · 경로 | `POST /users/login` |
| 인증 · 권한 | 필요 없음 |
| 요청 (Form Data) | `username`(= 이메일), `password` |
| 성공 응답 | **200** · `{"access_token": "...", "token_type": "bearer"}` + 쿠키 `refresh_token` (HttpOnly, 7일) |
| 실패 응답 | 401 이메일 또는 비밀번호 불일치 / 403 비활성 계정 |
| 비고 | 프론트엔드가 JSON이 아니라 Form Data로 보냄 → FastAPI `OAuth2PasswordRequestForm` 사용. Swagger의 Authorize 버튼으로도 로그인 가능 |

### 3.3 토큰 재발급 (NFR-USER-001)

| 항목 | 내용 |
|---|---|
| 메서드 · 경로 | `POST /users/refresh` |
| 인증 · 권한 | 쿠키의 `refresh_token` |
| 요청 | 본문 없음 |
| 성공 응답 | **200** · `{"access_token": "...", "token_type": "bearer"}` |
| 실패 응답 | 401 쿠키 없음·만료 |
| 비고 | 401이면 프론트엔드가 로그아웃 후 로그인 페이지로 이동 |

### 3.4 로그아웃 (REQ-USER-003)

| 항목 | 내용 |
|---|---|
| 메서드 · 경로 | `POST /users/logout` |
| 인증 · 권한 | 불필요 |
| 요청 | 본문 없음 |
| 성공 응답 | **200** · `{"detail": "로그아웃되었습니다."}` + `refresh_token` 쿠키 삭제 |
| 실패 응답 | 없음 |
| 비고 | 프론트엔드가 저장한 Access Token을 지우고 로그인 페이지로 이동<br>8일차: 회원 탈퇴 직후 · 토큰 만료 시 logout ↔ refresh 무한 반복을 막기 위해 로그인 확인 제거 |

### 3.5 회원 목록 조회 (REQ-USER-004)

| 항목 | 내용 |
|---|---|
| 메서드 · 경로 | `GET /admin/users` |
| 인증 · 권한 | 로그인 필요 · admin |
| 요청 (Query) | `query`(이메일 또는 이름 검색, 선택), `department`(부서 필터, 선택) |
| 성공 응답 | **200** · `[ { id, email, name, department, gender, phone_number, role, is_active } ]` |
| 실패 응답 | 401 토큰 없음·만료 / 403 admin이 아님 |
| 비고 | 응답 항목은 요구사항 정의서의 조회 가능 항목에 `role`을 추가함 (관리자 화면의 권한 선택칸에 현재 권한을 표시하기 위해, 팀 합의). 목록은 id 순으로 정렬. 예: `/admin/users?query=hong&department=developer` |

### 3.6 회원 권한 변경 (REQ-USER-005)

| 항목 | 내용 |
|---|---|
| 메서드 · 경로 | `PATCH /admin/users/role` |
| 인증 · 권한 | 로그인 필요 · admin |
| 요청 (JSON) | `user_id`, `new_role` (`pending` / `staff` / `admin`) |
| 성공 응답 | **200** · 변경된 회원 정보 |
| 실패 응답 | 400 본인 권한 변경 / 401 토큰 없음·만료 / 403 admin이 아님 / 404 회원 없음 / 422 잘못된 권한 값 |
| 비고 | 관리자가 실수로 본인 권한을 낮춰 관리자 기능을 못 쓰게 되는 것을 막기 위해 본인 권한은 변경할 수 없음. 예: `{"user_id": 3, "new_role": "staff"}` |

### 3.7 마이페이지 조회 (REQ-USER-006)

| 항목 | 내용 |
|---|---|
| 메서드 · 경로 | `GET /users/me` |
| 인증 · 권한 | 로그인 필요 · 전체 |
| 요청 | 없음 |
| 성공 응답 | **200** · `id`, `name`, `email`, `department`, `gender`, `phone_number`, `role` |
| 실패 응답 | 401 토큰 없음·만료·탈퇴한 회원 |
| 비고 | 응답 항목은 요구사항 정의서의 조회 가능 항목을 따름 |

### 3.8 회원 정보 수정 (REQ-USER-007)

| 항목 | 내용 |
|---|---|
| 메서드 · 경로 | `PATCH /users/me` |
| 인증 · 권한 | 로그인 필요 · 전체 |
| 요청 (JSON, Partial) | `department`, `phone_number` 중 입력한 항목만 |
| 성공 응답 | **200** · 수정된 회원 정보 (3.7과 같은 형태, `id` 포함) |
| 실패 응답 | 400 휴대폰 번호 중복 / 401 토큰 없음·만료 / 422 형식 오류 |
| 비고 | 입력하지 않은 항목은 그대로 유지 |

### 3.9 비밀번호 변경 (REQ-USER-008)

| 항목 | 내용 |
|---|---|
| 메서드 · 경로 | `PATCH /users/me/password` |
| 인증 · 권한 | 로그인 필요 · 전체 |
| 요청 (JSON) | `current_password`, `new_password` |
| 성공 응답 | **200** · `{"detail": "비밀번호가 변경되었습니다."}` |
| 실패 응답 | 400 기존 비밀번호 불일치 / 401 토큰 없음·만료 / 422 새 비밀번호 규칙 위반 |
| 비고 | 기존 비밀번호가 일치하는지 먼저 검증한 뒤 새 비밀번호를 암호화해 저장 |

### 3.10 회원 탈퇴 (REQ-USER-009)

| 항목 | 내용 |
|---|---|
| 메서드 · 경로 | `DELETE /users/me` |
| 인증 · 권한 | 로그인 필요 · 전체 |
| 요청 | 없음 |
| 성공 응답 | **204** · 응답 본문 없음, `refresh_token` 쿠키 삭제 |
| 실패 응답 | 401 토큰 없음·만료 |
| 비고 | DB에서 회원 정보를 즉시 삭제. 이 회원이 올린 X-ray 이미지는 `uploader_id`가 `NULL`로 바뀜 (4일차 FK 규칙 `SET NULL`) |

