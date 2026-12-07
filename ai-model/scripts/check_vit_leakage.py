from pathlib import Path
from collections import defaultdict, Counter
import csv

ROOT = Path(r'C:\vit\data')
SPLITS = ('train', 'valid', 'test')
EXTS = {'.jpg', '.jpeg', '.png', '.webp', '.bmp'}
OUT = Path(r'C:\vit')

def original_id(p):
    # Roboflow exports: 123_jpg.rf.<augmentation-hash>.jpg
    name = p.name
    if '.rf.' in name.lower():
        return name.lower().split('.rf.', 1)[0]
    return p.stem.lower()

if not all((ROOT / s).is_dir() for s in SPLITS):
    print('폴더를 찾지 못했습니다:', ROOT)
    print('train, valid, test 폴더가 모두 있는지 확인하세요.')
    input('엔터를 누르면 종료합니다...')
    raise SystemExit(1)

rows = []
by_id = defaultdict(list)
for split in SPLITS:
    for p in (ROOT / split).rglob('*'):
        if p.is_file() and p.suffix.lower() in EXTS:
            cls = p.relative_to(ROOT / split).parts[0]
            oid = original_id(p)
            record = {'split': split, 'class': cls, 'original_id': oid, 'filename': p.name, 'path': str(p)}
            rows.append(record)
            by_id[oid].append(record)

counts = Counter(r['split'] for r in rows)
unique_counts = {s: len({r['original_id'] for r in rows if r['split'] == s}) for s in SPLITS}
leaked = {oid: group for oid, group in by_id.items() if len({r['split'] for r in group}) > 1}
test_ids = {r['original_id'] for r in rows if r['split'] == 'test'}
train_ids = {r['original_id'] for r in rows if r['split'] == 'train'}
valid_ids = {r['original_id'] for r in rows if r['split'] == 'valid'}
test_overlap = test_ids & (train_ids | valid_ids)
label_conflicts = {oid: group for oid, group in by_id.items() if len({r['class'] for r in group}) > 1}

OUT.mkdir(exist_ok=True)
with (OUT / 'split_overlap_details.csv').open('w', newline='', encoding='utf-8-sig') as f:
    writer = csv.DictWriter(f, fieldnames=['original_id', 'split', 'class', 'filename', 'path'])
    writer.writeheader()
    for oid, group in sorted(leaked.items()):
        for r in group:
            writer.writerow({k: r[k] for k in writer.fieldnames})

with (OUT / 'all_image_groups.csv').open('w', newline='', encoding='utf-8-sig') as f:
    writer = csv.DictWriter(f, fieldnames=['original_id', 'split', 'class', 'filename', 'path'])
    writer.writeheader()
    for r in sorted(rows, key=lambda x: (x['original_id'], x['split'])):
        writer.writerow({k: r[k] for k in writer.fieldnames})

summary = [
    '=== ViT 데이터 중복 검사 ===',
    *(f'{s}: 이미지 {counts[s]}장 / 파일명 기준 원본 {unique_counts[s]}개' for s in SPLITS),
    f'전체 파일명 기준 원본: {len(by_id)}개',
    f'서로 다른 split에 나타나는 원본: {len(leaked)}개',
    f'test 원본 중 train/valid와 겹치는 원본: {len(test_overlap)}개 / {len(test_ids)}개',
    f'서로 다른 클래스에 나타나는 원본: {len(label_conflicts)}개',
    '',
    '주의: 이 검사는 Roboflow 파일명의 .rf. 앞부분으로 원본을 추정합니다.',
    '파일명 변경, 서로 다른 출처의 같은 이름, 다른 이름의 동일 사진은 추가 확인이 필요합니다.',
    '',
    '테스트와 학습/검증에 함께 있는 원본 (최대 30개):',
    *(f'  {oid}' for oid in sorted(test_overlap)[:30]),
    '',
    '저장 파일: C:\\vit\\split_overlap_details.csv, C:\\vit\\all_image_groups.csv',
]
report = '\n'.join(summary)
print(report)
(OUT / 'split_check_summary.txt').write_text(report, encoding='utf-8-sig')
