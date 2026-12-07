
from pathlib import Path
from getpass import getpass
import json
import time

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from inference_sdk import InferenceHTTPClient, InferenceConfiguration

# 테스트 이미지 경로
TEST_DIR = Path(r"C:\vit\data\test_unique")
OUTPUT_DIR = Path(r"C:\vit\comparison_results")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

WORKSPACE = "s-workspace-gj4hz"

WORKFLOWS = {
    "old": (
        "externalinjuryclassificatio-"
        "vexternalinjuryclassificatio-1-"
        "vit-base-patch16-224-in21k-t1-logic"
    ),
    "final": (
        "external-injury-final-1-"
        "vit-base-patch16-224-in21k-t1-"
        "vexternal-injury-final-1-"
        "vit-base-patch16-224-in21k-t1-logic"
    ),
}

CLASSES = [
    "abrasions",
    "bruise",
    "burn",
    "cut",
    "insect_bites",
]

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

# API 키는 화면에 표시되지 않음
api_key = getpass("Roboflow API Key: ").strip()

client = InferenceHTTPClient(
    api_url="https://serverless.roboflow.com",
    api_key=api_key,
).configure(
    InferenceConfiguration(api_key_transport="header")
)

images = []
for label in CLASSES:
    folder = TEST_DIR / label
    if not folder.is_dir():
        raise FileNotFoundError(f"폴더 없음: {folder}")

    for path in sorted(folder.iterdir()):
        if path.is_file() and path.suffix.lower() in EXTENSIONS:
            images.append((path, label))

print(f"\n테스트 이미지: {len(images)}장")
if len(images) != 200:
    raise ValueError("200장이 아닙니다. 폴더를 확인하세요.")

def extract_prediction(response):
    """Workflow 응답에서 분류 결과 추출"""
    if isinstance(response, list):
        for item in response:
            label, confidence = extract_prediction(item)
            if label:
                return label, confidence
        return "", None

    if not isinstance(response, dict):
        return "", None

    # top 클래스가 직접 반환되는 경우
    top = response.get("top")
    if isinstance(top, str) and top.strip():
        confidence = response.get("confidence")
        return top.strip(), confidence

    # predictions 배열이 반환되는 경우
    predictions = response.get("predictions")
    if isinstance(predictions, list) and predictions:
        valid = [
            p for p in predictions
            if isinstance(p, dict)
            and (p.get("class") or p.get("class_name"))
        ]
        if valid:
            best = max(
                valid,
                key=lambda p: float(p.get("confidence") or 0)
            )
            return (
                best.get("class") or best.get("class_name"),
                best.get("confidence"),
            )

    # Workflow의 중첩된 결과 탐색
    for value in response.values():
        if isinstance(value, (dict, list)):
            label, confidence = extract_prediction(value)
            if label:
                return label, confidence

    return "", None

records = []

for i, (path, true_label) in enumerate(images, 1):
    row = {
        "filename": path.name,
        "path": str(path),
        "true_label": true_label,
    }

    for model_name, workflow_id in WORKFLOWS.items():
        prediction = ""
        confidence = None
        error = ""

        try:
            response = client.run_workflow(
                workspace_name=WORKSPACE,
                workflow_id=workflow_id,
                images={"image": str(path)},
                use_cache=False,
            )

            prediction, confidence = extract_prediction(response)

            if not prediction:
                error = "EMPTY_PREDICTION"
                if i == 1:
                    print(
                        f"\n[{model_name}] 응답 예시:",
                        json.dumps(response, ensure_ascii=False)[:1500]
                    )

        except Exception as exc:
            error = f"{type(exc).__name__}: {str(exc)[:200]}"

        row[f"{model_name}_prediction"] = prediction
        row[f"{model_name}_confidence"] = confidence
        row[f"{model_name}_error"] = error
        row[f"{model_name}_correct"] = (
            prediction == true_label
            if prediction in CLASSES else False
        )

    records.append(row)

    # 중간 저장: 실행 도중 중단되어도 결과 보존
    if i % 10 == 0 or i == len(images):
        pd.DataFrame(records).to_csv(
            OUTPUT_DIR / "comparison_results.csv",
            index=False,
            encoding="utf-8-sig",
        )

    print(
        f"[{i}/{len(images)}] {true_label} | "
        f"기존: {row['old_prediction'] or '실패'} | "
        f"개선: {row['final_prediction'] or '실패'}"
    )

    time.sleep(0.15)

df = pd.DataFrame(records)

summary = []

for model_name in WORKFLOWS:
    predicted = df[f"{model_name}_prediction"].fillna("")
    valid = predicted.isin(CLASSES)
    correct = (predicted == df["true_label"]) & valid

    # 전체 200장을 분모로 사용
    overall_accuracy = correct.sum() / len(df)

    # 실패는 별도 분류로 집계
    evaluated_predictions = predicted.where(valid, "__FAILED__")
    labels = CLASSES + ["__FAILED__"]

    report = classification_report(
        df["true_label"],
        evaluated_predictions,
        labels=CLASSES,
        output_dict=True,
        zero_division=0,
    )

    matrix = confusion_matrix(
        df["true_label"],
        evaluated_predictions,
        labels=labels,
    )

    pd.DataFrame(
        matrix,
        index=labels,
        columns=labels,
    ).to_csv(
        OUTPUT_DIR / f"{model_name}_confusion_matrix.csv",
        encoding="utf-8-sig",
    )

    pd.DataFrame(report).transpose().to_csv(
        OUTPUT_DIR / f"{model_name}_classification_report.csv",
        encoding="utf-8-sig",
    )

    summary.append({
        "model": model_name,
        "total_images": len(df),
        "correct": int(correct.sum()),
        "failed": int((~valid).sum()),
        "accuracy_all_images": round(overall_accuracy, 4),
        "macro_precision": round(
            report["macro avg"]["precision"], 4
        ),
        "macro_recall": round(
            report["macro avg"]["recall"], 4
        ),
        "macro_f1": round(
            report["macro avg"]["f1-score"], 4
        ),
    })

summary_df = pd.DataFrame(summary)
summary_df.to_csv(
    OUTPUT_DIR / "summary.csv",
    index=False,
    encoding="utf-8-sig",
)

print("\n========== 비교 완료 ==========")
print(summary_df.to_string(index=False))
print("\n결과 저장:", OUTPUT_DIR)
