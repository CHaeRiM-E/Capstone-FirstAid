
from pathlib import Path
import pandas as pd
import shutil

CSV = Path(r"C:\vit\comparison_results_v3\comparison_results.csv")
OUT = Path(r"C:\vit\v3_error_images")

df = pd.read_csv(CSV).fillna("")
errors = df[df["final_prediction"] != df["true_label"]]

for _, row in errors.iterrows():
    src = Path(row["path"])
    true = row["true_label"]
    pred = row["final_prediction"] or "FAILED"

    folder = OUT / true
    folder.mkdir(parents=True, exist_ok=True)

    if src.exists():
        destination = folder / f"{src.stem}__pred_{pred}{src.suffix}"
        shutil.copy2(src, destination)
    else:
        print("파일 없음:", src)

print(f"\n오분류 {len(errors)}장 정리 완료!")
print("저장 위치:", OUT)
