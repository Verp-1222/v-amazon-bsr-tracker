#!/usr/bin/env python3
"""
Amazon BSR 数据对比脚本
对比两天的BSR前100数据，检测新上榜、落榜、排名上升/下降超过阈值的商品。

用法:
    python compare_bsr.py --today today.csv --yesterday yesterday.csv --threshold 10
"""

import argparse
import csv
import json
import os
import sys


def normalize_asin(asin):
    """标准化ASIN：去除首尾空格、统一大写、去除内部空白"""
    if not asin:
        return ''
    return str(asin).strip().upper().replace(' ', '')


def load_csv(filepath):
    """加载BSR CSV文件，返回以ASIN为key的字典"""
    if not os.path.exists(filepath):
        print(f"错误: 文件不存在 {filepath}", file=sys.stderr)
        sys.exit(1)

    data = {}
    duplicates = []
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            asin = normalize_asin(row.get('asin', ''))
            if not asin:
                continue
            if asin in data:
                duplicates.append(asin)
            try:
                rank = int(row.get('rank', 0))
            except (ValueError, TypeError):
                rank = 0
            data[asin] = {
                'asin': asin,
                'rank': rank,
                'title': row.get('title', ''),
                'price': row.get('price', ''),
                'rating': row.get('rating', ''),
                'review_count': row.get('review_count', ''),
                'image_url': row.get('image_url', ''),
                'category': row.get('category', ''),
                'date': row.get('date', ''),
                'parent_asin': row.get('parent_asin', ''),
            }
    if duplicates:
        print(f"警告: {filepath} 中发现重复ASIN {len(duplicates)}个: {duplicates[:5]}{'...' if len(duplicates)>5 else ''}", file=sys.stderr)
    return data


def compare(today_data, yesterday_data, threshold):
    """对比两天数据，返回变动分析"""
    today_asins = set(today_data.keys())
    yesterday_asins = set(yesterday_data.keys())

    # 新上榜：今天有，昨天没有
    new_entries = []
    for asin in today_asins - yesterday_asins:
        item = today_data[asin].copy()
        item['change_type'] = 'new'
        item['prev_rank'] = None
        item['rank_change'] = None
        new_entries.append(item)
    new_entries.sort(key=lambda x: x['rank'])

    # 落榜：昨天有，今天没有
    dropped = []
    for asin in yesterday_asins - today_asins:
        item = yesterday_data[asin].copy()
        item['change_type'] = 'dropped'
        item['prev_rank'] = item['rank']
        item['rank'] = None
        item['rank_change'] = None
        dropped.append(item)
    dropped.sort(key=lambda x: x['prev_rank'])

    # 变体替换检测：同一父体ASIN下，子体A掉榜、子体B新上榜
    variation_pairs = []
    new_by_parent = {}
    dropped_by_parent = {}
    for item in new_entries:
        parent = item.get('parent_asin', '').strip()
        if parent:
            new_by_parent.setdefault(parent, []).append(item)
    for item in dropped:
        parent = item.get('parent_asin', '').strip()
        if parent:
            dropped_by_parent.setdefault(parent, []).append(item)

    for parent_asin in set(new_by_parent.keys()) & set(dropped_by_parent.keys()):
        for new_item in new_by_parent[parent_asin]:
            for drop_item in dropped_by_parent[parent_asin]:
                new_item['change_type'] = 'variation_new'
                new_item['variation_pair_asin'] = drop_item['asin']
                drop_item['change_type'] = 'variation_dropped'
                drop_item['variation_pair_asin'] = new_item['asin']
                variation_pairs.append({
                    'parent_asin': parent_asin,
                    'new_asin': new_item['asin'],
                    'new_rank': new_item['rank'],
                    'dropped_asin': drop_item['asin'],
                    'dropped_prev_rank': drop_item['prev_rank'],
                })

    # 重新排序（变体替换的排在前面，方便查看）
    new_entries.sort(key=lambda x: (0 if x['change_type'] == 'variation_new' else 1, x['rank']))
    dropped.sort(key=lambda x: (0 if x['change_type'] == 'variation_dropped' else 1, x['prev_rank']))

    # 共同在榜：计算排名变动
    common_asins = today_asins & yesterday_asins
    risers = []
    fallers = []
    unchanged = []

    for asin in common_asins:
        today_rank = today_data[asin]['rank']
        prev_rank = yesterday_data[asin]['rank']
        rank_change = prev_rank - today_rank  # 正数=上升，负数=下降

        item = today_data[asin].copy()
        item['prev_rank'] = prev_rank
        item['rank_change'] = rank_change

        if rank_change >= threshold:
            item['change_type'] = 'riser'
            risers.append(item)
        elif rank_change <= -threshold:
            item['change_type'] = 'faller'
            fallers.append(item)
        else:
            item['change_type'] = 'unchanged'
            unchanged.append(item)

    risers.sort(key=lambda x: -x['rank_change'])  # 上升最多的排前面
    fallers.sort(key=lambda x: x['rank_change'])   # 下降最多的排前面

    # 全部当天数据（带变动信息）
    all_today = []
    for asin, item in today_data.items():
        item_copy = item.copy()
        if asin in yesterday_asins:
            prev_rank = yesterday_data[asin]['rank']
            item_copy['prev_rank'] = prev_rank
            item_copy['rank_change'] = prev_rank - item['rank']
            if item_copy['rank_change'] >= threshold:
                item_copy['change_type'] = 'riser'
            elif item_copy['rank_change'] <= -threshold:
                item_copy['change_type'] = 'faller'
            else:
                item_copy['change_type'] = 'unchanged'
        else:
            item_copy['prev_rank'] = None
            item_copy['rank_change'] = None
            item_copy['change_type'] = 'new'
        all_today.append(item_copy)
    all_today.sort(key=lambda x: x['rank'])

    # 安全检查：确保没有ASIN同时出现在新上榜和落榜中（理论上不可能，作为数据完整性校验）
    new_asin_set = set(x['asin'] for x in new_entries)
    dropped_asin_set = set(x['asin'] for x in dropped)
    overlap = new_asin_set & dropped_asin_set
    if overlap:
        print(f"警告: 发现 {len(overlap)} 个ASIN同时出现在新上榜和落榜中: {overlap}", file=sys.stderr)
        print("这通常是由于ASIN提取不一致（大小写/空格）或数据重复导致，已通过标准化处理", file=sys.stderr)

    # 统计纯新上榜和纯落榜（排除变体替换）
    pure_new_count = sum(1 for x in new_entries if x['change_type'] == 'new')
    pure_dropped_count = sum(1 for x in dropped if x['change_type'] == 'dropped')
    variation_new_count = sum(1 for x in new_entries if x['change_type'] == 'variation_new')
    variation_dropped_count = sum(1 for x in dropped if x['change_type'] == 'variation_dropped')

    result = {
        'threshold': threshold,
        'summary': {
            'today_count': len(today_data),
            'yesterday_count': len(yesterday_data),
            'new_count': len(new_entries),
            'dropped_count': len(dropped),
            'riser_count': len(risers),
            'faller_count': len(fallers),
            'unchanged_count': len(unchanged),
            'variation_replacement_count': len(variation_pairs),
            'pure_new_count': pure_new_count,
            'pure_dropped_count': pure_dropped_count,
        },
        'new_entries': new_entries,
        'dropped': dropped,
        'risers': risers,
        'fallers': fallers,
        'all_today': all_today,
        'variation_pairs': variation_pairs,
    }
    return result


def main():
    parser = argparse.ArgumentParser(description='对比两天的亚马逊BSR数据')
    parser.add_argument('--today', required=True, help='今天的BSR CSV文件路径')
    parser.add_argument('--yesterday', required=True, help='昨天的BSR CSV文件路径')
    parser.add_argument('--threshold', type=int, default=10, help='排名变动阈值（默认10名）')
    parser.add_argument('--output', help='输出JSON文件路径（默认打印到stdout）')
    args = parser.parse_args()

    today_data = load_csv(args.today)
    yesterday_data = load_csv(args.yesterday)

    result = compare(today_data, yesterday_data, args.threshold)

    output_json = json.dumps(result, ensure_ascii=False, indent=2)

    if args.output:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(output_json)
        print(f"对比结果已保存到: {args.output}")
    else:
        print(output_json)

    # 打印摘要
    s = result['summary']
    print(f"\n=== 变动摘要 (阈值: {args.threshold}名) ===")
    print(f"  新上榜: {s['new_count']} 个 (其中变体替换: {s.get('variation_replacement_count', 0)} 对)")
    print(f"  落榜: {s['dropped_count']} 个")
    print(f"  上升显著: {s['riser_count']} 个")
    print(f"  下降显著: {s['faller_count']} 个")
    print(f"  变动不大: {s['unchanged_count']} 个")
    if result.get('variation_pairs'):
        print(f"\n  变体替换详情:")
        for pair in result['variation_pairs']:
            print(f"    父体 {pair['parent_asin']}: 昨#{pair['dropped_prev_rank']} {pair['dropped_asin']} → 今#{pair['new_rank']} {pair['new_asin']}")


if __name__ == '__main__':
    main()
