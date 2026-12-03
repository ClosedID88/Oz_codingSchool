from enum import Enum


# 성별
class Gender(str, Enum):
    M = "M"
    F = "F"


# 사용자 권한
class Role(str, Enum):
    PENDING = "PENDING"
    STAFF = "STAFF"
    ADMIN = "ADMIN"


# 소속 부서
class Department(str, Enum):
    MEDICAL = "MEDICAL"
    DEV = "DEV"
    RESEARCH = "RESEARCH"