
from pathlib import Path
from getpass import getpass
from pprint import pprint

from inference_sdk import InferenceHTTPClient, InferenceConfiguration

# 1. 테스트 사진 폴더
test_dir = Path(r"C:\vit\data\test_unique\cut")

# 2. 173번 사진 찾기
images = sorted(test_dir.glob("173_jpg*"))

if not images:
    raise FileNotFoundError("173번 사진을 찾을 수 없습니다.")

image = images[0]

print("=" * 50)
print("ViT 모델 단일 사진 테스트")
print("=" * 50)
print("사진:", image.name)
print("실제 정답: cut (베임)")

# 3. Roboflow API 키 입력
api_key = getpass("\nRoboflow Private API Key: ").strip()

client = InferenceHTTPClient(
    api_url="https://serverless.roboflow.com",
    api_key=api_key
).configure(
    InferenceConfiguration(api_key_transport="header")
)

# 4. 기존 ViT Workflow
workflow_id = (
    "external-injury-final-1-vit-base-patch16-224-in21k-t1-"
    "vexternal-injury-final-1-vit-base-patch16-224-in21k-t1-logic"
)

# 5. AI 테스트 실행
try:
    result = client.run_workflow(
        workspace_name="s-workspace-gj4hz",
        workflow_id=workflow_id,
        images={"image": str(image)},
        use_cache=False
    )

    # AI가 반환한 원본 데이터
    print("\n========== AI 원본 응답 ==========")
    pprint(result, sort_dicts=False)

    # 6. 예측 결과 확인
    print("\n========== 분석 결과 ==========")

    prediction = result[0]["predictions"]

    predicted = prediction.get("top")
    confidence = prediction.get("confidence")

    print("실제 정답: cut")
    print("AI 예측:", repr(predicted))
    print("신뢰도 원본값:", repr(confidence))

    if predicted in (None, ""):
        print("\n예측 클래스가 비어 있습니다.")
        print("원본 응답에서 클래스별 점수를 확인해야 합니다.")
    elif predicted == "cut":
        print("\n결과: 정답")
    else:
        print("\n결과: 오답")

except Exception as e:
    print("\n========== 오류 발생 ==========")
    print("오류 종류:", type(e).__name__)
    print("오류 내용:", str(e))

print("\n테스트 종료")
