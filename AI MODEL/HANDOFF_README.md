# MOVAR V7 AI API — 백엔드 인수인계

이 ZIP에는 학습용 이미지와 train/val/test.csv가 없습니다. 추론에 필요한 API 코드,
EUPE 소스, 사전학습 가중치, V7 최종 가중치가 포함됩니다.

## 1. 환경 설치
- Python 3.10+ 권장; 가능하면 `ENVIRONMENT_FROM_AI_PC.txt`에 적힌 버전에 맞추세요.
- PyTorch + torchvision은 백엔드 컴퓨터 OS/GPU(CUDA/CPU)에 맞춰 별도로 설치하세요.
- 그 외 모델 의존성은 `ENVIRONMENT_FROM_AI_PC.txt`와 실제 import 오류를 확인하여
  설치하세요. 최소한 numpy, Pillow, albumentations 2.x, opencv-python 또는
  opencv-python-headless, pandas, scikit-learn, timm 등이 필요할 수 있습니다.
  EUPE 내부 코드의 추가 의존성도 확인해야 합니다.
- `python -m pip install -r requirements-api.txt`

## 2. 실행 (압축을 푼 폴더의 최상위에서)
```bash
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```
같은 컴퓨터에 백엔드와 AI API가 실행된다면 127.0.0.1:8000으로 호출하면 됩니다.
백엔드가 별도 컴퓨터에 있다면 방화벽과 네트워크, 인증 등 접근 설정이 필요합니다.

## 3. 작동 확인
```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/predict -F "file=@sample.jpg"
```
브라우저에서 http://127.0.0.1:8000/docs 로 테스트할 수 있습니다.

## 4. API 계약
- GET /health : 모델 로딩 상태 JSON
- POST /predict : multipart/form-data, 파일 필드 이름 `file`
- 지원: JPEG, PNG, WEBP / 최대 10MiB
- 응답: model, input, inference_size, symptoms[6], inference_time_ms, notice
- 각 증상: key, name, grade(0~3), grade_label, score, class_scores
- score/class_scores는 미보정 Softmax 값으로 의학적 확률이 아닙니다.
- 업로드 이미지는 이 API 코드에서 디스크에 보관하지 않습니다.

## 5. 주의
- 학습/Validation CSV 및 원본 데이터는 이 추론 서버에 필요하지 않습니다.
- 버전은 V7; Validation mean macro F1 약 0.594866. 이는 Test 성능이 아닙니다.
- 공개 서비스 전 인증·HTTPS·로그의 개인정보 보호·요청 제한 등이 필요합니다.
- 가중치와 데이터의 이용/재배포 조건을 검토하세요.
- 현재 코드가 Python 환경별로 완전히 재현되는지는 수신자 기기에서 테스트해야 합니다.
