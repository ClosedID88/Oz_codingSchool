from enum import Enum


# 성별
class Gender(str, Enum):
    M = "male"
    F = "female"


# 사용자 권한
class Role(str, Enum):
    PENDING = "pending"
    STAFF = "staff"
    ADMIN = "admin"


# 소속 부서
class Department(str, Enum):
    MEDICAL = "medical team"
    DEV = "developer"
    RESEARCH = "researcher"