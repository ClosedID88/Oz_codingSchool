# 6일차 환자 관리 · 진료기록 API 설계

## 목차
1. [공통 규칙](#1-공통-규칙)
2. [API 목록](#2-api-목록)
3. [API 상세 명세](#3-api-상세-명세)

---

## 1. 공통 규칙

### 1.1 인증

| 항목 | 규칙 |
|---|---|
| 인증이 필요한 요청 | 헤더 `Authorization: Bearer <access_token>` |
| 토큰 없음 · 만료 | 401 |

- 토큰 발급 · 재발급 규칙은 5일차 설계 문서 1.1을 따름

### 1.2 권한

| 허용 대상 | 해당 API |
|---|---|
| `staff`, `admin` (의료 부서 `medical team` 소속) | 환자 등록 · 진료기록 등록 (2개) |
| `staff`, `admin` | 나머지 환자 · 진료기록 API (6개) |

- `pending`(대기자)은 사용 불가 (5일차 1.2와 동일)
- 권한이 없으면 403
- 환자 등록 · 진료기록 등록은 권한(`role`)과 소속 부서(`department`)를 모두 확인함
- 나머지 API는 권한(`role`)만 확인하며 부서(`department`)는 확인하지 않음
- 뼈대에서 권한 확인 함수 `StaffUser`, `MedicalUser` 제공

### 1.3 값 표기

API 요청 · 응답의 이름과 값은 프론트엔드(`static/`) 기준으로 하고, DB는 4일차 그대로 둠

| 항목 | API (요청 · 응답) | DB |
|---|---|---|
| 연락처 | 필드 이름 `phone_number` | 컬럼 이름 `phone` |
| 성별 | 값 `male`, `female` | 값 `M`, `F` |

- 연락처: 응답 스키마에서 DB의 `phone` 값을 `phone_number`로 연결 (DB · 마이그레이션 변경 없음)
- 연락처 형식은 5일차 1.4와 동일 (숫자만 11자리, `010`으로 시작)
- 성별: 5일차 1.3과 동일

### 1.4 에러 응답

| 상태코드 | 의미 |
|---|---|
| 400 | 요청은 맞지만 처리 불가 |
| 401 | 인증 실패 |
| 403 | 권한 부족 |
| 404 | 대상 없음 |
| 422 | 입력 형식 오류 |

- 형식: `{"detail": "에러 메시지"}`
- 422는 FastAPI 기본 형식으로 자동 응답하므로, 각 API 명세에는 상황만 적음

### 1.5 성능

- 모든 API는 3초 이내에 응답 (NFR-PTNT-001, NFR-MDR-001)

### 1.6 기타 결정사항

| 항목 | 결정 |
|---|---|
| 환자 응답 항목 | 공동 뼈대의 `PatientResponse`(`id`, `name`, `age`, `gender`, `phone_number`, `created_at`, `updated_at`)를 기본으로 사용. 다른 항목이 필요한 API는 담당자가 별도 스키마를 만들어 사용 (공동 스키마는 수정하지 않음) |
| X-Ray 저장 위치 | 서버의 `media/xrays/` 폴더에 저장 |
| X-Ray 경로 형식 | DB `image_url`에 `/media/xrays/<파일명>` 형식으로 저장. 상세 조회는 그대로 응답, 파일 삭제는 맨 앞 `/`를 뺀 경로로 파일을 찾음 |
| X-Ray 촬영 일시 | `shooting_datetime`은 NOT NULL 유지, 프론트엔드가 보내지 않으므로 진료기록 등록 시점의 현재 시각으로 저장 |

---

## 2. API 목록

경로 앞에 공통으로 `/api/v1`이 붙음 (예: `/api/v1/patients`)

| 요구사항 | 기능 | 메서드 | 경로 |
|---|---|---|---|
| REQ-PTNT-001 | 환자 등록 | POST | `/patients` |
| REQ-PTNT-002 | 환자 목록 조회 | GET | `/patients` |
| REQ-PTNT-003 | 환자 상세 조회 | GET | `/patients/{patient_id}` |
| REQ-PTNT-004 | 환자 정보 수정 | PATCH | `/patients/{patient_id}` |
| REQ-PTNT-005 | 환자 삭제 | DELETE | `/patients/{patient_id}` |
| REQ-MDR-001 | 진료기록 등록 | POST | `/medical-records` |
| REQ-MDR-002 | 진료기록 목록 조회 | GET | `/patients/{patient_id}/medical-records` |
| REQ-MDR-003 | 진료기록 상세 조회 | GET | `/medical-records/{record_id}` |

- 경로는 프론트엔드(`static/apis.js`)가 호출하는 형태와 동일하게 맞춤

---

## 3. API 상세 명세

<!--
작성 방법
- 자기 담당 API 칸만 작성
- 요청 표의 위치: `path`(경로), `query`(쿼리), `body(JSON)`, `body(Form)` 중 하나
- 요청이 없으면 표 대신 `없음`이라고 적음
- 응답 필드 중 설명이 필요한 것은 비고에 적음
- 실패 응답의 422는 상황만 적음 (1.4 참고)
-->

### 3.1 환자 등록
<!-- [담당: A] -->

| 항목 | 내용 |
|---|---|
| 요구사항 | REQ-PTNT-001 |
| 메서드 · 경로 | `POST /patients` |
| 설명 | 신규 환자 정보 등록 |
| 인증 · 권한 | 로그인 필요 · `MedicalUser` |

#### 요청

| 이름 | 위치 | 타입 | 필수 | 설명 |
|---|---|---|---|---|
| `name` | body(JSON) | string | O | 2~30자 |
| `age` | body(JSON) | integer | O | 0~150세 |
| `gender` | body(JSON) | string | O | `male` / `female` |
| `phone_number` | body(JSON) | string | O | 010으로 시작하는 숫자 11자리 |

#### 성공 응답

- 상태코드: **201**

```json
{
  "id": 1,
  "name": "홍길동",
  "age": 35,
  "gender": "male",
  "phone_number": "01012345678",
  "created_at": "2026-12-07T16:00:00",
  "updated_at": "2026-12-07T16:00:00"
}
```

#### 실패 응답

| 상태코드 | 상황 | `detail` 메시지 |
|---|---|---|
| 401 | 인증 실패 | 공통 인증 규칙에 따름 |
| 403 | 권한 부족 · 비활성 계정 | 공통 권한 규칙에 따름 |
| 422 | 필수 항목 누락 · 입력 형식 오류 | - |

#### 비고

- 공통 응답 스키마 `PatientResponse` 사용
- 연락처 중복 허용, DB의 `phone` 컬럼에 저장
- 성별은 필수 입력 항목이므로 `patient.py`의 `gender`를 `nullable=False`로 변경하고 Alembic 마이그레이션 수행 예정

---

### 3.2 환자 목록 조회

| 항목 | 내용 |
|---|---|
| 요구사항 | REQ-PTNT-002 |
| 메서드 · 경로 | `GET /patients` |
| 설명 | 등록된 환자 목록을 조회하며 이름 검색 및 성별·나이 범위 필터링을 제공한다. |
| 인증 · 권한 | `StaffUser` (`get_staff_user`) 적용: 토큰·회원·활성 상태 확인 후 `staff`, `admin`만 허용. 부서는 확인하지 않음 |

#### 요청

| 이름 | 위치 | 타입 | 필수 | 설명 |
|---|---|---|---|---|
| `name` | `query` | `string` | 선택 | 환자 이름 검색 (부분 일치) |
| `gender` | `query` | `string` | 선택 | 성별 필터 (`male`, `female`) |
| `min_age` | `query` | `integer` | 선택 | 최소 나이 필터 (0~150, 이상) |
| `max_age` | `query` | `integer` | 선택 | 최대 나이 필터 (0~150, 이하) |

#### 성공 응답

- 상태코드: `200 OK`

```json
[
  {
    "id": 1,
    "name": "홍길동",
    "age": 45,
    "gender": "male",
    "phone_number": "01012345678",
    "created_at": "2026-12-07T10:00:00",
    "updated_at": "2026-12-07T10:00:00"
  }
]
```

#### 실패 응답

| 상태코드 | 상황 | `detail` 메시지 |
|---|---|---|
| `401` | 토큰 없음·만료·위조, 탈퇴한 회원 | `Not authenticated` / `토큰이 만료되었습니다.` / `유효하지 않은 토큰입니다.` / `존재하지 않는 회원입니다.` |
| `403` | 비활성화된 계정 또는 `staff`, `admin`이 아닌 사용자 (`pending`) | `비활성화된 계정입니다.` / `승인된 사용자만 이용할 수 있습니다.` |
| `422` | 쿼리 파라미터 타입/형식 오류 (`gender` 허용 값 외 입력, 나이가 정수가 아니거나 0~150 범위를 벗어남 등) | - |

#### 비고

- 기본 환자 응답 스키마(`PatientResponse`: `id`, `name`, `age`, `gender`, `phone_number`, `created_at`, `updated_at`)를 사용하며, 프론트엔드(`static/pages.js`) 기준 `phone_number` 및 `male`/`female` 값으로 반환함
- 검색·필터 파라미터가 없으면 전체 환자 목록을 반환하고, 여러 개 지정 시 AND 조건으로 필터링함

---

### 3.3 환자 상세 조회
<!-- [담당: C] -->

| 항목 | 내용 |
|---|---|
| 요구사항 | REQ-PTNT-003 |
| 메서드 · 경로 | `GET /patients/{patient_id}` |
| 설명 | 환자 상세 페이지에서 특정 환자의 정보를 조회 |
| 인증 · 권한 | 로그인 필요 · `StaffUser` (`staff`, `admin`) |

#### 요청

| 이름 | 위치 | 타입 | 필수 | 설명 |
|---|---|---|---|---|
| `patient_id` | path | integer | Y | 조회할 환자 ID |

#### 성공 응답

- 상태코드: 200

```json
{
  "name": "홍길동",
  "gender": "male",
  "phone_number": "01012345678",
  "age": 45
}
```

#### 실패 응답

| 상태코드 | 상황 | `detail` 메시지 |
|---|---|---|
| 401 | 토큰 없음 · 만료 · 위조, 탈퇴한 회원 | `Not authenticated` / `토큰이 만료되었습니다.` / `유효하지 않은 토큰입니다.` / `존재하지 않는 회원입니다.` |
| 403 | `pending` 회원, 비활성화된 계정 | `승인된 사용자만 이용할 수 있습니다.` / `비활성화된 계정입니다.` |
| 404 | 해당 ID의 환자가 없음 | `존재하지 않는 환자입니다.` |
| 422 | `patient_id`가 정수가 아님 | (1.4 참고) |

#### 비고

- 응답 항목은 요구사항(REQ-PTNT-003)의 확인 가능 항목 4개만 포함 → 공동 `PatientResponse` 대신 상세용 스키마를 별도로 작성 (1.6 참고)

---

### 3.4 환자 정보 수정
<!-- [담당: C] -->

| 항목 | 내용 |
|---|---|
| 요구사항 | REQ-PTNT-004 |
| 메서드 · 경로 | `PATCH /patients/{patient_id}` |
| 설명 | 환자 상세 페이지의 정보 수정 모달에서 환자의 이름 · 연락처를 수정 |
| 인증 · 권한 | 로그인 필요 · `StaffUser` (`staff`, `admin`) |

#### 요청

| 이름 | 위치 | 타입 | 필수 | 설명 |
|---|---|---|---|---|
| `patient_id` | path | integer | Y | 수정할 환자 ID |
| `name` | body(JSON) | string | N | 새 이름 (2~30자) |
| `phone_number` | body(JSON) | string | N | 새 연락처 (1.3 형식) |

```json
{
  "name": "홍길순",
  "phone_number": "01098765432"
}
```

#### 성공 응답

- 상태코드: 200

```json
{
  "id": 3,
  "name": "홍길순",
  "age": 45,
  "gender": "male",
  "phone_number": "01098765432",
  "created_at": "2026-12-07T10:00:00",
  "updated_at": "2026-12-07T17:00:00"
}
```

#### 실패 응답

| 상태코드 | 상황 | `detail` 메시지 |
|---|---|---|
| 401 | 토큰 없음 · 만료 · 위조, 탈퇴한 회원 | `Not authenticated` / `토큰이 만료되었습니다.` / `유효하지 않은 토큰입니다.` / `존재하지 않는 회원입니다.` |
| 403 | `pending` 회원, 비활성화된 계정 | `승인된 사용자만 이용할 수 있습니다.` / `비활성화된 계정입니다.` |
| 404 | 해당 ID의 환자가 없음 | `존재하지 않는 환자입니다.` |
| 422 | 연락처 형식 오류, 이름이 2자 미만 또는 30자 초과, `patient_id`가 정수가 아님 | (1.4 참고) |

#### 비고

- 보내지 않았거나 빈칸(`""`)인 항목은 수정하지 않고 그대로 유지 (Partial 수정)
- 수정할 항목이 하나도 없으면 아무것도 바꾸지 않고 200 응답
- 수정 가능한 항목은 요구사항대로 이름 · 연락처뿐 (나이 · 성별은 수정 불가)
- 응답은 공동 `PatientResponse` 사용 (1.6 참고), `updated_at`이 수정 시각으로 바뀜
- 이름 2~30자는 3.1 환자 등록과 같은 기준 (최대 30자는 DB 컬럼 크기 `String(30)`에 맞춤), 요청 스키마에서 먼저 검사함

---

### 3.5 환자 삭제
<!-- [담당: C] -->

| 항목 | 내용 |
|---|---|
| 요구사항 | REQ-PTNT-005 |
| 메서드 · 경로 | `DELETE /patients/{patient_id}` |
| 설명 | 환자 상세 페이지의 삭제 버튼으로 환자 정보와 관련 데이터를 모두 영구 삭제 |
| 인증 · 권한 | 로그인 필요 · `StaffUser` (`staff`, `admin`) |

#### 요청

| 이름 | 위치 | 타입 | 필수 | 설명 |
|---|---|---|---|---|
| `patient_id` | path | integer | Y | 삭제할 환자 ID |

#### 성공 응답

- 상태코드: 204
- 응답 본문 없음

#### 실패 응답

| 상태코드 | 상황 | `detail` 메시지 |
|---|---|---|
| 401 | 토큰 없음 · 만료 · 위조, 탈퇴한 회원 | `Not authenticated` / `토큰이 만료되었습니다.` / `유효하지 않은 토큰입니다.` / `존재하지 않는 회원입니다.` |
| 403 | `pending` 회원, 비활성화된 계정 | `승인된 사용자만 이용할 수 있습니다.` / `비활성화된 계정입니다.` |
| 404 | 해당 ID의 환자가 없음 | `존재하지 않는 환자입니다.` |
| 422 | `patient_id`가 정수가 아님 | (1.4 참고) |

#### 비고

- 함께 삭제되는 데이터
  - DB: 해당 환자의 진료기록(`medical_records`), X-Ray 이미지 정보(`xray_images`), AI 분석 결과(`ai_analysis_results`) → FK의 `ON DELETE CASCADE`로 자동 삭제
  - 파일: `media/xrays/`에 저장된 해당 환자의 X-Ray 이미지 파일 → 직접 삭제 (1.6 경로 형식 참고)
- 삭제 확인 팝업은 프론트엔드에서 처리하므로 API는 요청을 받으면 바로 삭제
- 삭제 후에는 복구할 수 없음

---

### 3.6 진료기록 등록
<!-- [담당: D] -->

| 항목 | 내용 |
|---|---|
| 요구사항 | REQ-MDR-001 |
| 메서드 · 경로 | `POST /medical-records` |
| 설명 | 환자를 골라 진료 정보(차트 넘버 · 증상)와 흉부 X-Ray 이미지를 함께 등록. 이미지는 서버에 파일로 저장하고 진료기록 · X-Ray 정보를 DB에 저장 |
| 인증 · 권한 | 로그인 필요, 권한 `staff` · `admin` + 부서 `medical team` (`MedicalUser`) |

#### 요청

- 요청 형식: `multipart/form-data` (이미지 파일을 함께 보내므로 JSON이 아님)

| 이름 | 위치 | 타입 | 필수 | 설명 |
|---|---|---|---|---|
| `patient_id` | body(Form) | integer | O | 진료기록을 등록할 환자 ID |
| `chart_number` | body(Form) | string | O | 진료 차트 넘버, 1~50자, 중복 불가 |
| `symptoms` | body(Form) | string | O | 진료된 증상, 1자 이상 |
| `xray_image` | body(Form) | file | O | 촬영된 흉부 X-Ray 이미지 파일 (이미지 형식만) |

#### 성공 응답

- 상태코드: `201 Created`

```json
{
  "id": 1,
  "patient_id": 3,
  "chart_number": "CH-20261207-001",
  "symptoms": "기침, 발열 3일",
  "xray_image_url": "/media/xrays/3f2b9c0e8a1d4c7e9b6a.png",
  "created_at": "2026-12-07T16:40:00"
}
```

#### 실패 응답

| 상태코드 | 상황 | `detail` 메시지 |
|---|---|---|
| 400 | 이미 등록된 차트 넘버 | `이미 등록된 차트 넘버입니다.` |
| 400 | 이미지가 아닌 파일 업로드 | `이미지 파일만 업로드할 수 있습니다.` |
| 401 | 토큰 없음 · 만료 | (5일차 공통) |
| 403 | 권한이 `pending`인 사용자 | (뼈대 `MedicalUser` 메시지) |
| 403 | 부서가 `medical team`이 아닌 사용자 | (뼈대 `MedicalUser` 메시지) |
| 403 | 비활성화된 계정 | `비활성화된 계정입니다.` |
| 404 | 없는 환자 ID | `존재하지 않는 환자입니다.` |
| 422 | 필수 항목 누락, 차트 넘버 50자 초과, 증상 빈 값 | |

#### 비고

- 권한 확인 순서 (1.2): 로그인 · 활성 계정 확인(`CurrentUser`) → `staff` 또는 `admin` 확인 → 부서 `medical team` 확인 → 진료기록 등록 실행
- 이미지 저장: `media/xrays/<랜덤 이름>.<원래 확장자>` (파일명이 겹쳐 덮어써지지 않도록 랜덤 이름 사용)
- DB 저장
  - `medical_records`: `patient_id`, `chart_number`, `symptoms`
  - `xray_images`: `record_id`(방금 만든 진료기록), `uploader_id`(로그인한 사용자), `image_url`(`/media/xrays/<파일명>`), `shooting_datetime`(등록 시점 현재 시각, 1.6 참고)
- 진료기록 · X-Ray 저장 중 실패하면 둘 다 저장하지 않고, 이미 저장한 이미지 파일도 삭제함
- 응답의 `xray_image_url`은 진료기록 상세 조회(3.8)와 같은 이름을 사용
- FastAPI에서 Form 필드를 Pydantic 모델 하나로 묶고 파일을 따로 받으면 422 오류가 나므로, Form 필드를 하나씩 받음 (참고자료 StackOverflow, 팀 레포 FastAPI 0.135.3에서 확인)

---

### 3.7 진료기록 목록 조회
<!-- [담당: A] -->

| 항목 | 내용 |
|---|---|
| 요구사항 | REQ-MDR-002 |
| 메서드 · 경로 | `GET /patients/{patient_id}/medical-records` |
| 설명 | 해당 환자의 진료기록 목록 조회 |
| 인증 · 권한 | 로그인 필요 · `StaffUser` |

#### 요청

| 이름 | 위치 | 타입 | 필수 | 설명 |
|---|---|---|---|---|
| `patient_id` | path | integer | O | 환자 고유 ID |

#### 성공 응답

- 상태코드: **200**

```json
[
  {
    "id": 1,
    "chart_number": "CHART-001",
    "symptoms": "기침 및 호흡곤란",
    "created_at": "2026-12-07T16:00:00"
  },
  {
    "id": 2,
    "chart_number": "CHART-002",
    "symptoms": "발열 및 흉통",
    "created_at": "2026-12-07T16:30:00"
  }
]
```

#### 실패 응답

| 상태코드 | 상황 | `detail` 메시지 |
|---|---|---|
| 401 | 인증 실패 | 공통 인증 규칙에 따름 |
| 403 | 권한 부족 · 비활성 계정 | 공통 권한 규칙에 따름 |
| 404 | 해당 환자 없음 | 존재하지 않는 환자입니다. |
| 422 | `patient_id` 입력 형식 오류 | - |

#### 비고

- 응답 항목은 요구사항 정의서의 조회 가능 항목을 따름
- `symptoms`가 100자를 초과하면 처음 100자 뒤에 `...`을 붙여 반환함 (DB 원본 유지)
- 진료기록이 없는 경우 빈 배열 `[]` 반환
- 목록은 `id` 오름차순으로 정렬함

---

### 3.8 진료기록 상세 조회

| 항목 | 내용 |
|---|---|
| 요구사항 | REQ-MDR-003 |
| 메서드 · 경로 | `GET /medical-records/{record_id}` |
| 설명 | 특정 진료기록의 상세 정보 및 흉부 X-Ray 이미지 정보를 조회한다. |
| 인증 · 권한 | `StaffUser` (`get_staff_user`) 적용: 토큰·회원·활성 상태 확인 후 `staff`, `admin`만 허용. 부서는 확인하지 않음 |

#### 요청

| 이름 | 위치 | 타입 | 필수 | 설명 |
|---|---|---|---|---|
| `record_id` | `path` | `integer` | 필수 | 조회할 진료기록 고유 ID |

#### 성공 응답

- 상태코드: `200 OK`

```json
{
  "id": 1,
  "patient_id": 1,
  "chart_number": "CHART-20261207-001",
  "symptoms": "기침 및 발열이 3일간 지속됨",
  "xray_image_url": "/media/xrays/sample.png",
  "created_at": "2026-12-07T10:30:00",
  "updated_at": "2026-12-07T10:30:00"
}
```

#### 실패 응답

| 상태코드 | 상황 | `detail` 메시지 |
|---|---|---|
| `401` | 토큰 없음·만료·위조, 탈퇴한 회원 | `Not authenticated` / `토큰이 만료되었습니다.` / `유효하지 않은 토큰입니다.` / `존재하지 않는 회원입니다.` |
| `403` | 비활성화된 계정 또는 `staff`, `admin`이 아닌 사용자 (`pending`) | `비활성화된 계정입니다.` / `승인된 사용자만 이용할 수 있습니다.` |
| `404` | 해당 `record_id`의 진료기록이 없음 | `존재하지 않는 진료기록입니다.` |
| `422` | `record_id`가 정수가 아님 | - |

#### 비고

- 프론트엔드(`static/pages.js`)가 `record.id`, `record.chart_number`, `record.symptoms`, `record.created_at`, `record.xray_image_url`을 참조하므로 `xray_image_url`을 포함함 (이미지가 없으면 `null`, 경로는 `/media/xrays/<파일명>` 형식)
- AI 분석 결과(`analyses`)는 별도 API로 조회하므로 본 응답에는 포함하지 않음
