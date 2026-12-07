from pathlib import Path
from getpass import getpass
from collections import Counter
import csv

from inference_sdk import InferenceHTTPClient, InferenceConfiguration

BASE = Path(r"C:\vit")
TEST_DIR = BASE / "data" / "test_unique"
OUTPUT = BASE / "vit_unique_results.csv"
REPORT = BASE / "vit_unique_report.txt"
CLASSES = ["abrasions", "bruise", "burn", "cut", "insect_bites"]
EXTS = {".jpg", ".jpeg", ".png", ".webp"}
WORKFLOW_ID = (
    "external-injury-final-1-vit-base-patch16-224-in21k-t1-"
    "vexternal-injury-final-1-vit-base-patch16-224-in21k-t1-logic"
)

if not TEST_DIR.is_dir():
    raise SystemExit(f"테스트 폴더를 찾을 수 없습니다: {TEST_DIR}")

items = []
for expected in CLASSES:
    folder = TEST_DIR / expected
    if not folder.is_dir():
        print(f"주의: 폴더 없음: {folder}")
        continue
    items.extend((p, expected) for p in sorted(folder.iterdir())
                 if p.is_file() and p.suffix.lower() in EXTS)
if not items:
    raise SystemExit("테스트할 이미지가 없습니다.")

print(f"평가 대상: {len(items)}장")
for cls in CLASSES:
    print(f"  {cls}: {sum(y == cls for _, y in items)}장")

api_key = getpass("Roboflow Private API Key: ").strip()
client = InferenceHTTPClient(
    api_url="https://serverless.roboflow.com", api_key=api_key
).configure(InferenceConfiguration(api_key_transport="header"))

rows = []
for idx, (image, expected) in enumerate(items, 1):
    predicted, confidence, error = "", "", ""
    try:
        result = client.run_workflow(
            workspace_name="s-workspace-gj4hz",
            workflow_id=WORKFLOW_ID,
            images={"image": str(image)},
            use_cache=False,
        )
        prediction = result[0]["predictions"]
        predicted = str(prediction["top"])
        confidence = float(prediction["confidence"])
        if predicted not in CLASSES:
            error = f"알 수 없는 예측 클래스: {predicted}"
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"

    valid = not error
    rows.append({
        "filename": image.name, "path": str(image), "actual": expected,
        "predicted": predicted, "confidence": confidence,
        "correct": int(predicted == expected) if valid else "", "error": error,
    })
    status = "오류" if error else ("정답" if predicted == expected else "오답")
    print(f"[{idx}/{len(items)}] {expected} / {image.name}: {status}")
    if error:
        print(f"  {error}")

    # 중간에 중단되더라도 지금까지의 결과를 보존합니다.
    with OUTPUT.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

valid_rows = [r for r in rows if not r["error"]]
correct = sum(r["correct"] for r in valid_rows)
errors = len(rows) - len(valid_rows)
lines = [
    "ViT 원본 대표 이미지 평가 결과",
    f"평가 대상: {len(items)}장",
    f"평가 성공: {len(valid_rows)}장 / 오류: {errors}장",
    f"정답: {correct}장",
    f"정확도(성공한 평가 기준): {correct / len(valid_rows):.2%}" if valid_rows else "정확도: 계산 불가",
    "",
    "클래스별 지표 (Precision / Recall / F1 / Support)",
]
for cls in CLASSES:
    tp = sum(r["actual"] == cls and r["predicted"] == cls for r in valid_rows)
    fp = sum(r["actual"] != cls and r["predicted"] == cls for r in valid_rows)
    fn = sum(r["actual"] == cls and r["predicted"] != cls for r in valid_rows)
    support = sum(r["actual"] == cls for r in valid_rows)
    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0
    lines.append(f"{cls:15s} {precision:.3f} / {recall:.3f} / {f1:.3f} / {support}")

lines += ["", "혼동행렬 (행=실제, 열=예측)", "순서: " + ", ".join(CLASSES)]
for actual in CLASSES:
    counts = [sum(r["actual"] == actual and r["predicted"] == pred for r in valid_rows)
              for pred in CLASSES]
    lines.append(f"{actual:15s} {counts}")

REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")
print("\n" + "\n".join(lines))
print(f"\n사진별 결과: {OUTPUT}")
print(f"요약 보고서: {REPORT}")
