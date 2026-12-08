"""
AI 폐렴 예측 모델 (과제 1)

- 서버가 켜질 때 main.py 의 lifespan 이 load_model() 을 한 번 불러 모델을 메모리에 올려 둠 (설계 문서 1.6)
  → 요청이 올 때마다 파일을 다시 읽지 않아서 빠름 (NFR-PRED-002: 3초 이내)
- 가중치 파일: worker/models/model_state_dict.pth (구조는 빼고 숫자(가중치)만 들어 있는 파일)
- 사용법: from worker.model import predict, MODEL_NAME
          result = predict(이미지_파일_경로)   # {"is_pneumonia": True, "confidence": 0.9731}
"""
from pathlib import Path

import torch
from PIL import Image
from torch import nn
from torchvision import transforms

MODEL_PATH = Path(__file__).resolve().parent / "models" / "model_state_dict.pth"   # 가중치 파일 위치
MODEL_NAME = "SimpleCNN-Pneumonia-v1"   # DB ai_model 칸에 저장할 이름 (같은 모델로 예측했는지 판단 기준, 회의 결정)
IMAGE_SIZE = 128                        # 모델이 받는 사진 크기: 128 x 128
PNEUMONIA_INDEX = 1                     # 모델 출력 2개 중 1번 = 폐렴, 0번 = 정상


# ===== 1. 모델 구조 =====
# 가중치 파일 안의 이름(conv.0, conv.3, fc.1)과 똑같이 만들어야 가중치가 들어감
class SimpleCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(1, 16, kernel_size=3, padding=1),    # conv.0: 흑백(1장) → 특징 16장
            nn.ReLU(),                                     # conv.1
            nn.MaxPool2d(2),                               # conv.2: 크기 절반 128 → 64
            nn.Conv2d(16, 32, kernel_size=3, padding=1),   # conv.3: 특징 16장 → 32장
            nn.ReLU(),                                     # conv.4
            nn.MaxPool2d(2),                               # conv.5: 크기 절반 64 → 32
        )
        self.fc = nn.Sequential(
            nn.Flatten(),                                  # fc.0: 32장 x 32 x 32 를 한 줄로 펼침
            nn.Linear(32 * 32 * 32, 2),                    # fc.1: 숫자 2개로 (0번 정상, 1번 폐렴)
        )

    def forward(self, x):
        return self.fc(self.conv(x))


# ===== 2. 모델 불러오기 (서버 시작 시 lifespan 에서 한 번) =====
model: SimpleCNN | None = None                             # 메모리에 올라간 모델을 담아 둘 자리 (처음엔 비어 있음)


def load_model() -> SimpleCNN:
    global model                                           # 위의 model 자리에 넣기 위해
    model = SimpleCNN()                                    # 빈 구조를 먼저 만들고
    state_dict = torch.load(
        MODEL_PATH,
        map_location="cpu",                                # GPU(cuda:0)에서 저장된 파일 → CPU로 불러옴
        weights_only=True,                                 # 숫자(가중치)만 읽음 (안전)
    )
    model.load_state_dict(state_dict)                      # 가중치를 구조에 채워 넣음
    model.eval()                                           # 예측 모드로 바꿈 (학습 모드 X)

    with torch.no_grad():                                  # 준비 운동: 가짜 사진으로 한 번 돌려 둠
        model(torch.zeros(1, 1, IMAGE_SIZE, IMAGE_SIZE))   # → 첫 요청이 느려지지 않음 (3초 규칙)
    return model



# ===== 3. 사진 손질 =====
preprocess = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),           # 128 x 128 크기로
    transforms.ToTensor(),                                 # 숫자 묶음(텐서)으로, 값은 0~1
])


# ===== 4. 예측 =====
def predict(image_path: str | Path) -> dict:
    """사진 경로를 받아 {"is_pneumonia": bool, "confidence": 0~1 숫자} 를 돌려줌"""
    if model is None:                                      # 서버 시작 때 load_model() 이 안 불렸으면
        raise RuntimeError("모델이 아직 로딩되지 않았습니다.")
    with Image.open(image_path) as image:
        image = image.convert("L")                         # 흑백(L) 1채널로 (컬러·투명·16비트 사진도 모두 흑백으로)
        x = preprocess(image).unsqueeze(0)                 # 사진 1장 → [1, 1, 128, 128] 모양 (맨 앞 1 = 사진 개수)

    with torch.no_grad():                                  # 예측만 하니까 학습용 계산은 끔 (빠르고 메모리 절약)
        probs = torch.softmax(model(x), dim=1)[0]          # 숫자 2개 → 합이 1인 확률 2개

    pneumonia_prob = probs[PNEUMONIA_INDEX].item()         # 폐렴일 확률
    is_pneumonia = pneumonia_prob >= 0.5                   # 절반 이상이면 폐렴
    confidence = pneumonia_prob if is_pneumonia else 1 - pneumonia_prob   # 고른 답의 확률

    return {"is_pneumonia": is_pneumonia, "confidence": confidence}
