
from pathlib import Path
from PIL import Image, ImageOps
import imagehash
import csv

ROOT = Path(r"C:\vit\data_old")
TEST = Path(r"C:\vit\data\test_unique")
REFERENCE = [ROOT / "train", ROOT / "valid"]

THRESHOLD = 6
EXTS = {".jpg", ".jpeg", ".png", ".webp"}

def image_files(folder):
    if not folder.exists():
        raise FileNotFoundError(f"폴더 없음: {folder}")
    return sorted(
        p for p in folder.rglob("*")
        if p.is_file() and p.suffix.lower() in EXTS
    )

def hashes(path):
    with Image.open(path) as img:
        img = ImageOps.exif_transpose(img).convert("RGB")
        variants = [
            img,
            ImageOps.mirror(img),
            ImageOps.flip(img),
            img.rotate(90, expand=True),
            img.rotate(180, expand=True),
            img.rotate(270, expand=True),
            ImageOps.mirror(img.rotate(90, expand=True)),
            ImageOps.flip(img.rotate(90, expand=True)),
        ]
        return [imagehash.phash(x) for x in variants]

print("학습·검증 사진 불러오는 중...")

reference_files = []
for folder in REFERENCE:
    reference_files.extend(image_files(folder))

test_files = image_files(TEST)

print("학습·검증:", len(reference_files), "장")
print("테스트:", len(test_files), "장")

# 비교용 해시 생성
reference_hashes = []
for i, path in enumerate(reference_files, 1):
    try:
        reference_hashes.append((path, hashes(path)))
    except Exception as e:
        print("읽기 실패:", path, e)
    if i % 200 == 0:
        print("기준 사진 처리:", i, "/", len(reference_files))

results = []

for i, test_path in enumerate(test_files, 1):
    try:
        test_hashes = hashes(test_path)
        best_distance = 65
        best_path = None

        for ref_path, ref_hashes in reference_hashes:
            distance = min(
                a - b
                for a in test_hashes
                for b in ref_hashes
            )
            if distance < best_distance:
                best_distance = distance
                best_path = ref_path

        if best_distance <= THRESHOLD:
            status = "중복 의심"
        else:
            status = "유사 사진 미발견"

        results.append({
            "test_image": str(test_path),
            "closest_reference": str(best_path),
            "distance": best_distance,
            "status": status,
        })

        print(
            f"[{i}/{len(test_files)}] "
            f"{test_path.name[:24]} "
            f"거리={best_distance} / {status}"
        )

    except Exception as e:
        results.append({
            "test_image": str(test_path),
            "closest_reference": "",
            "distance": "",
            "status": f"검사 실패: {e}",
        })

output = Path(r"C:\vit\image_overlap_old_results.csv")

with output.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "test_image",
            "closest_reference",
            "distance",
            "status",
        ]
    )
    writer.writeheader()
    writer.writerows(results)

suspected = sum(
    r["status"] == "중복 의심" for r in results
)

failed = sum(
    r["status"].startswith("검사 실패") for r in results
)

print("\n========== 검사 완료 ==========")
print("테스트 사진:", len(test_files))
print("중복 의심:", suspected)
print("검사 실패:", failed)
print("결과 파일:", output)
print("주의: 유사도 검사는 독립성을 확정하지 않습니다.")
