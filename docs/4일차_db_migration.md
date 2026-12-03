# 4일차 DB 모델 작성 & 마이그레이션

> ERD를 참고해 SQLAlchemy ORM으로 모델 5개를 작성하고, Alembic 마이그레이션으로 MySQL에 스키마를 적용함

---

## 목차
0. [과제 개요](#0-과제-개요)
1. [작업 개요](#1-작업-개요)
2. [ERD 변경 사항](#2-erd-변경-사항)
3. [마이그레이션 수행](#3-마이그레이션-수행)
4. [DB 스키마 확인](#4-db-스키마-확인)

---

## 0. 과제 개요

ERD(설계도)를 보고 SQLAlchemy로 테이블 모델을 파이썬 코드로 작성하고, Alembic 마이그레이션으로 실제 DB에 테이블을 생성함

- **모델 작성**: ERD의 테이블 5개를 파이썬 클래스로 옮김 (테이블당 파일 1개)
  - 대상 테이블: `users`(유저), `patients`(환자), `medical_records`(진료기록), `xray_images`(X-ray 이미지), `ai_analysis_results`(AI 분석 결과)
  - 과제 안내는 `apps/models/`이지만, 팀 프로젝트 구조에 맞춰 `app/models/`에 작성함
- **마이그레이션**: Alembic이 모델을 보고 '테이블 생성 지시서'(마이그레이션 파일)를 만들고, 그대로 DB에 적용

### 목표 (단계 완료 조건)

| | 조건 | 결과 |
|---|---|---|
| ① | 모델 파일과 마이그레이션 파일이 PR을 통해 `develop` 브랜치에 merge | 모델 PR merge 완료, 마이그레이션 PR 진행 |
| ② | DB Viewer로 DB에 스키마(테이블 구조)가 적용된 모습을 확인 | ✅ [4. DB 스키마 확인](#4-db-스키마-확인) |
| ③ | `docs/4일차_db_migration.md` 파일에 확인 캡처 이미지 업로드 | ✅ 이 문서 |

### 진행 순서

| 순서 | 할 일 | 결과물 |
|---|---|---|
| 1 | 사용할 DB 종류 정하기 | MySQL로 결정 |
| 2 | 공통 파일(Enum) 작성 후 develop에 먼저 올리기 | `app/models/enums.py` (Base는 `app/core/db/databases.py`에 기존 작성됨) |
| 3 | 테이블 1개씩 맡아 각자 작업 브랜치에서 모델 파일 작성 | `app/models/테이블명.py` |
| 4 | PR 올리고 리뷰 받은 뒤 develop에 merge | 모델 5개가 develop에 모임 |
| 5 | 마이그레이션 파일 1개 생성 → DB에 적용 | `alembic/versions/db108ae7c962_create_initial_tables.py` |
| 6 | DB Viewer로 테이블 5개가 ERD대로 생겼는지 확인 | 스크린샷 |
| 7 | 문서 정리 및 이미지 업로드 | `docs/4일차_db_migration.md` |
| 8 | PR → 리뷰 → merge | 과제 완료 |

> **용어** ERD = 테이블 설계도 / 모델 = 설계도를 코드로 쓴 것 / 스키마 = DB 안의 표 구조 / 마이그레이션 = DB 구조 변경 기록을 만들고 적용하는 것

---

## 1. 작업 개요

| 항목 | 내용 |
|---|---|
| DB | MySQL 26.10 (로컬 설치) |
| 데이터베이스 | `ai_health` |
| ORM | SQLAlchemy 2.x (`Mapped`, `mapped_column`) |
| 마이그레이션 | Alembic |
| 모델 위치 | `app/models/` (테이블당 파일 1개) |

### 작성한 모델

| 파일 | 클래스 | 테이블 |
|---|---|---|
| `users.py` | `User` | `users` |
| `patient.py` | `Patient` | `patients` |
| `medical_record.py` | `MedicalRecord` | `medical_records` |
| `xray_images.py` | `XrayImage` | `xray_images` |
| `ai_analysis_results.py` | `AIAnalysisResult` | `ai_analysis_results` |
| `enums.py` | `Gender`, `Role`, `Department` | (공통 Enum) |

### FK 관계

| FK 컬럼 | 참조 | 삭제 규칙 |
|---|---|---|
| `medical_records.patient_id` | `patients.id` | CASCADE |
| `xray_images.record_id` | `medical_records.id` | CASCADE |
| `xray_images.uploader_id` | `users.id` | SET NULL |
| `ai_analysis_results.record_id` | `medical_records.id` | CASCADE |

---

## 2. ERD 변경 사항

팀 논의를 거쳐 ERD 원본에서 아래 2가지를 수정함

| 컬럼 | 원본 | 변경 | 이유 |
|---|---|---|---|
| `xray_images.uploader_id` | NOT NULL | **NULL 허용** | 삭제 규칙(SET NULL)과 NOT NULL이 충돌함 |
| `users.id` | integer | **bigint** | `uploader_id`(bigint)와 FK 타입을 맞춤 (MySQL은 FK 양쪽 타입이 같아야 함) |

---

## 3. 마이그레이션 수행

### 사전 준비

```sql
CREATE DATABASE ai_health;                                         -- 빈 데이터베이스 생성
CREATE USER 'ozcoding'@'localhost' IDENTIFIED BY 'pw1234';         -- .env.example과 같은 계정 생성
GRANT ALL PRIVILEGES ON ai_health.* TO 'ozcoding'@'localhost';    -- ai_health 권한 부여
```

- 프로젝트 루트에 `.env` 작성 (`.env.example` 참고, Git에는 올리지 않음)
- `app/models/__init__.py`에 모델 5개를 import해야 Alembic이 테이블을 인식함

### 실행 명령어

```powershell
alembic revision --autogenerate -m "create initial tables"   # 모델과 DB를 비교해 마이그레이션 파일 생성
alembic upgrade head                                         # 마이그레이션 파일대로 DB에 테이블 생성
```

### 실행 결과

- `Detected added table` 5개 감지 → `db108ae7c962_create_initial_tables.py` 생성
- `Running upgrade -> db108ae7c962` → DB에 적용 완료

![alembic 마이그레이션 결과](alembic_migration.png)

---

## 4. DB 스키마 확인

VS Code 확장 **ERD Renderer & Database Visualizer**로 `ai_health` DB에 접속해 확인함
→ **6 tables · 4 relations** (모델 5개 + `alembic_version`)

### 컬럼 구조 및 ERD

![DB Viewer 확인 화면](db_viewer.png)

### ERD

![ERD](erd.png)

> `alembic_version`: Alembic이 현재 적용된 마이그레이션 버전을 기록하는 테이블
> `bool` 타입은 MySQL에서 `tinyint(1)`로 생성됨 (0 = False, 1 = True)
