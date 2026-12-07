
import os
import csv
import getpass
from pathlib import Path
from collections import Counter
from inference_sdk import InferenceHTTPClient, InferenceConfiguration
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

ROOT = Path(r"C:\vit\data\test")
CLASSES = ["abrasions", "bruise", "burn", "cut", "insect_bites"]
ALIASES = {
    "abrasions": "abrasions",
    "abrasion": "abrasions",
    "bruise": "bruise",
    "bruises": "bruise",
    "burn": "burn",
    "burns": "burn",
    "cut": "cut",
    "cuts": "cut",
    "insect_bites": "insect_bites",
}
WORKFLOW = (
    "external-injury-final-1-vit-base-patch16-224-in21k-t1-"
    "vexternal-injury-final-1-vit-base-patch16-224-in21k-t1-logic"
)

key = getpass.getpass("Roboflow Private API Key: ").strip()
client = InferenceHTTPClient(
    api_url="https://serverless.roboflow.com",
    api_key=key
).configure(InferenceConfiguration(api_key_transport="header"))

images = []
for folder in ROOT.iterdir():
    if not folder.is_dir():
        continue
    truth = ALIASES.get(folder.name.lower())
    if not truth:
        print("알 수 없는 폴더:", folder.name)
        continue
    for path in folder.rglob("*"):
        if path.is_file() and path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
            images.append((path, truth))

print("전체 테스트 이미지:", len(images))
if not images:
    raise SystemExit("테스트 이미지가 없습니다. 압축 해제 경로를 확인하세요.")

rows = []
for i, (path, truth) in enumerate(images, 1):
    try:
        result = client.run_workflow(
            workspace_name="s-workspace-gj4hz",
            workflow_id=WORKFLOW,
            images={"image": str(path)},
            use_cache=True
        )
        pred_data = result[0]["predictions"]
        predicted = ALIASES.get(pred_data["top"], pred_data["top"])
        confidence = float(pred_data["confidence"])
        status = "정답" if predicted == truth else "오답"
    except Exception as e:
        predicted = ""
        confidence = 0.0
        status = "API오류"
        print("오류:", path.name, str(e)[:160])

    rows.append({
        "filename": str(path),
        "actual": truth,
        "predicted": predicted,
        "confidence": round(confidence, 4),
        "result": status
    })
    print(f"[{i}/{len(images)}] {truth} -> {predicted} ({status})")

    # 중간에 중단되더라도 결과 보존
    with open(r"C:\vit\test_results.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

valid = [r for r in rows if r["result"] != "API오류"]
print("\n테스트 전체:", len(images))
print("평가 성공:", len(valid))
print("API 오류:", len(images) - len(valid))

if valid:
    y_true = [r["actual"] for r in valid]
    y_pred = [r["predicted"] for r in valid]
    print("\n전체 정확도:", f"{accuracy_score(y_true, y_pred)*100:.2f}%")
    print("\n클래스별 평가:")
    print(classification_report(y_true, y_pred, labels=CLASSES, zero_division=0))
    print("\n혼동행렬 (행=정답, 열=예측):")
    print("클래스 순서:", CLASSES)
    print(confusion_matrix(y_true, y_pred, labels=CLASSES))

print("\n상세 결과 저장: C:\\vit\\test_results.csv")
