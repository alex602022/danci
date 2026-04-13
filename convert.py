"""
将欧路词典导出的 CSV 生词本转换为 words.json
用法: python3 convert.py
"""
import csv
import json
import re
import os

CSV_PATH = os.path.expanduser('~/Desktop/我的学习记录_Apr 10, 2026.csv')
OUTPUT_PATH = os.path.join(os.path.dirname(__file__), 'words.json')


def extract_phonetic(raw: str) -> str:
    """从 '英:/xxx/ 美:/xxx/' 中提取英音，或返回任意 /xxx/ 格式"""
    if not raw:
        return ''
    m = re.search(r'英:(/[^/\s]+/)', raw)
    if m:
        return m.group(1)
    m = re.search(r'(/[^/\s]+/)', raw)
    if m:
        return m.group(1)
    return raw.strip()


def main():
    words = []

    with open(CSV_PATH, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)  # 跳过表头

        for row in reader:
            if len(row) < 4:
                continue

            idx          = row[0].strip()
            word         = row[1].strip() if len(row) > 1 else ''
            phonetic_raw = row[2].strip() if len(row) > 2 else ''
            definition   = row[3].strip() if len(row) > 3 else ''
            notes        = row[4].strip() if len(row) > 4 else ''

            if not word or not idx.isdigit():
                continue

            words.append({
                'id':           idx,
                'word':         word,
                'phonetic':     extract_phonetic(phonetic_raw),
                'phonetic_raw': phonetic_raw,
                'definition':   definition,
                'notes':        notes,
            })

    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(words, f, ensure_ascii=False, indent=2)

    print(f'✓ 已转换 {len(words)} 个单词 → {OUTPUT_PATH}')


if __name__ == '__main__':
    main()
