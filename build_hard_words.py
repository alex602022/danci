"""
从 ECDICT 开源词库 (https://github.com/skywind3000/ECDICT) 筛选出
CET-6 及以上难度的单词，生成精简的 hard_words.json，供 index.html
在渲染短语时标注高亮 + 音标使用。

不需要经常运行 —— 只有想更换难度阈值或更新词库时才需要重新生成。

用法:
  1. 下载 ECDICT 的 ultimate.csv:
     curl -L https://raw.githubusercontent.com/skywind3000/ECDICT/master/ecdict.csv -o ecdict.csv
  2. python3 build_hard_words.py [ecdict.csv 路径，默认当前目录下的 ecdict.csv]

注意: ecdict.csv 本身约 60MB+，不需要（也不应该）提交进本仓库，
只有筛选后的 hard_words.json 会被提交。
"""
import csv
import json
import os
import sys

OUTPUT_PATH = os.path.join(os.path.dirname(__file__), 'hard_words.json')

# 只保留六级及以上难度的词：CET-6 / 考研 / 托福 / 雅思 / GRE
LEVEL_TAGS = {'cet6', 'ky', 'toefl', 'ielts', 'gre'}

# 展示优先级：多个 tag 命中时，取"最难"的一个作为展示等级
LEVEL_PRIORITY = ['gre', 'toefl', 'ielts', 'ky', 'cet6']
LEVEL_LABELS = {
    'gre':   'GRE',
    'toefl': 'TOEFL',
    'ielts': 'IELTS',
    'ky':    '考研',
    'cet6':  'CET6',
}


def pick_level(tags: set) -> str:
    for t in LEVEL_PRIORITY:
        if t in tags:
            return LEVEL_LABELS[t]
    return ''


def main():
    csv_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), 'ecdict.csv')
    if not os.path.exists(csv_path):
        print(f'找不到 {csv_path}，请先下载 ECDICT 的 ecdict.csv（见文件头部说明）')
        sys.exit(1)

    result = {}
    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            word = (row.get('word') or '').strip()
            if not word or ' ' in word or not word.isalpha():
                continue  # 只保留单个英文单词，跳过词组/带符号条目

            tags = set((row.get('tag') or '').split())
            hit = tags & LEVEL_TAGS
            if not hit:
                continue

            phonetic = (row.get('phonetic') or '').strip()
            level = pick_level(hit)

            key = word.lower()
            # 同一单词可能因大小写变体重复出现，保留第一条有效数据即可
            if key not in result:
                result[key] = {'phonetic': phonetic, 'level': level}

    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f'✓ 已筛选 {len(result)} 个 CET-6+ 单词 → {OUTPUT_PATH}')


if __name__ == '__main__':
    main()
