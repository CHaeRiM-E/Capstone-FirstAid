from pathlib import Path
import pandas as pd
import shutil

csv_path = Path(r"C:\vit\common_errors.csv")
output = Path(r"C:\vit\common_error_images")

df = pd.read_csv(csv_path).fillna("")

copied = 0

for _, row in df.iterrows():
    src = Path(row["path"])
    label = row["true_label"]

    dest_folder = output / label
    dest_folder.mkdir(parents=True, exist_ok=True)

    if src.exists():
        dest = dest_folder / src.name
        shutil.copy2(src, dest)
        copied += 1
    else:
        print("파일 없음:", src)

print(f"복사 완료: {copied}장")
print("저장 위치:", output)