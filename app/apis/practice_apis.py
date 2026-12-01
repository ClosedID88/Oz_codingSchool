from fastapi import APIRouter                                   # 라우터 클래스

router = APIRouter(prefix="/practice_api", tags=["practice"])   # 모든 경로 앞에 /practice_api, Swagger에서 practice 그룹

user_list = [                                                   # 기본 회원 데이터
	{
		"id": 1,
		"name": "홍길동",
		"age": 24,
		"email": "gildong24@example.com",
		"password": "Password1234!!"
	},
	{
		"id": 2,
		"name": "장문복",
		"age": 21,
		"email": "moonluck12@example.com",
		"password": "Check1321!"
	},
	{
		"id": 3,
		"name": "임우진",
		"age": 31,
		"email": "limousine33@example.com",
		"password": "lwsPAssword12@"
	}
]