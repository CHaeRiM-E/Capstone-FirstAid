from pathlib import Path
import shutil
import csv
import re

SOURCE = Path(r'C:\vit\data\test')
DEST = Path(r'C:\vit\data\test_unique')
IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.webp', '.bmp'}

if not SOURCE.is_dir():
    raise SystemExit(f'테스트 폴더가 없습니다: {SOURCE}')
if DEST.exists() and any(DEST.rglob('*')):
    raise SystemExit(f'출력 폴더가 이미 존재합니다: {DEST}\n기존 결과를 보호하기 위해 중단합니다. 폴더 이름을 변경한 후 다시 실행하세요.')

# Roboflow names: original_name.rf.<augmentation_hash>.jpg
pattern = re.compile(r'^(.*?)\.rf\.[a-fA-F0-9]+$', re.IGNORECASE)
rows = []
total = 0
for cls_dir in sorted(p for p in SOURCE.iterdir() if p.is_dir()):
    images = sorted((p for p in cls_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS), key=lambda p: p.name.lower())
    groups = {}
    for p in images:
        stem = p.stem
        match = pattern.match(stem)
        original_id = match.group(1) if match else stem
        groups.setdefault(original_id, []).append(p)
    for original_id, variants in sorted(groups.items()):
        chosen = variants[0]  # Fixed rule, independent of model predictions
        out = DEST / cls_dir.name / chosen.name
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(chosen, out)
        rows.append((cls_dir.name, original_id, len(variants), str(chosen), str(out)))
    total += len(images)
    print(f'{cls_dir.name}: {len(images)}장 -> {len(groups)}장')

manifest = DEST / 'selected_images.csv'
with manifest.open('w', newline='', encoding='utf-8-sig') as f:
    writer = csv.writer(f)
    writer.writerow(['class', 'original_id', 'variants_in_test', 'source_path', 'copied_path'])
    writer.writerows(rows)
print(f'\n완료: 전체 {total}장 -> {len(rows)}장')
print(f'추출 폴더: {DEST}')
print(f'선택 기록: {manifest}')
print('주의: 파일명 기반 그룹화이며 실제 이미지 중복/학습셋 누출 검증은 별도로 필요합니다.')
