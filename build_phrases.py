"""
合并短语来源，生成/更新 phrases.json

两个来源都会被读取并合并（按短语原文去重，已存在的不会重复添加）:
  1. phrases_source.md —— 手动维护的文本文件，想到就加一段
  2. 项目根目录下任意 phrase_inbox*.json —— 从网页应用「导出草稿」下载的文件

用法:
  python3 build_phrases.py
"""
import glob
import json
import os
import re
from datetime import date

BASE_DIR = os.path.dirname(__file__)
SOURCE_MD = os.path.join(BASE_DIR, 'phrases_source.md')
PHRASES_JSON = os.path.join(BASE_DIR, 'phrases.json')


def normalize(text: str) -> str:
    return re.sub(r'\s+', ' ', text or '').strip()


def parse_source_md(path: str):
    """解析 phrases_source.md，返回 [{text, note, source}]"""
    if not os.path.exists(path):
        return []

    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 去掉开头的 HTML 注释说明块
    content = re.sub(r'<!--.*?-->', '', content, flags=re.S)

    blocks = re.split(r'^\s*---\s*$', content, flags=re.M)
    entries = []
    for block in blocks:
        lines = [l.strip() for l in block.strip().splitlines() if l.strip()]
        if not lines:
            continue

        text_lines = []
        note = ''
        source = ''
        for line in lines:
            m_note = re.match(r'备注[:：]\s*(.*)', line)
            m_source = re.match(r'来源[:：]\s*(.*)', line)
            if m_note:
                note = m_note.group(1).strip()
            elif m_source:
                source = m_source.group(1).strip()
            elif not note and not source:
                text_lines.append(line)

        text = normalize(' '.join(text_lines))
        if text:
            entries.append({'text': text, 'note': note, 'source': source})

    return entries


def parse_inbox_files(base_dir: str):
    """解析项目根目录下的 phrase_inbox*.json，返回 [{text, note, source, date}]"""
    entries = []
    files = sorted(glob.glob(os.path.join(base_dir, 'phrase_inbox*.json')))
    for path in files:
        try:
            with open(path, 'r', encoding='utf-8') as f:
                items = json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            print(f'! 跳过 {os.path.basename(path)}：{e}')
            continue

        count = 0
        for item in items:
            text = normalize(item.get('text', ''))
            if not text:
                continue
            captured_at = (item.get('capturedAt') or '')[:10]
            entries.append({
                'text': text,
                'note': item.get('note', ''),
                'source': item.get('source', ''),
                'date': captured_at or date.today().isoformat(),
            })
            count += 1
        print(f'  读取 {os.path.basename(path)}：{count} 条（合并完成后可手动删除该文件）')

    return entries


def main():
    existing = []
    if os.path.exists(PHRASES_JSON):
        with open(PHRASES_JSON, 'r', encoding='utf-8') as f:
            existing = json.load(f)

    existing_texts = {normalize(e['text']) for e in existing}
    max_id = max((int(e['id']) for e in existing), default=0)

    added = 0

    print('解析 phrases_source.md ...')
    for entry in parse_source_md(SOURCE_MD):
        if entry['text'] in existing_texts:
            continue
        max_id += 1
        existing.append({
            'id': str(max_id),
            'text': entry['text'],
            'note': entry['note'],
            'source': entry['source'],
            'date': date.today().isoformat(),
        })
        existing_texts.add(entry['text'])
        added += 1

    print('解析 phrase_inbox*.json ...')
    for entry in parse_inbox_files(BASE_DIR):
        if entry['text'] in existing_texts:
            continue
        max_id += 1
        existing.append({
            'id': str(max_id),
            'text': entry['text'],
            'note': entry['note'],
            'source': entry['source'],
            'date': entry['date'],
        })
        existing_texts.add(entry['text'])
        added += 1

    with open(PHRASES_JSON, 'w', encoding='utf-8') as f:
        json.dump(existing, f, ensure_ascii=False, indent=2)

    print(f'✓ 新增 {added} 条，phrases.json 现有 {len(existing)} 条')


if __name__ == '__main__':
    main()
