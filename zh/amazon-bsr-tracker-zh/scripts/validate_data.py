#!/usr/bin/env python3
"""
Amazon BSR 采集数据校验脚本
检查采集到的BSR数据是否完整，输出缺失字段报告。

用法:
    python validate_data.py --data bsr_data/bsr_US_kitchen_20260911.csv
    python validate_data.py --data today.csv --min-count 95
    python validate_data.py --data today.csv --require-100
"""

import argparse
import csv
import os
import sys


def load_csv(filepath):
    if not os.path.exists(filepath):
        print(f"错误: 文件不存在 {filepath}", file=sys.stderr)
        sys.exit(1)
    data = []
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append(row)
    return data


def is_empty(value):
    """判断字段是否为空"""
    if value is None:
        return True
    v = str(value).strip()
    return v == '' or v.lower() in ('n/a', 'na', 'none', 'null', '-')


def validate(data, min_count=95, require_100=False):
    """校验数据完整性，返回校验结果字典。
    require_100=True时开启严格模式：总数必须=100，排名1-100必须连续。
    """
    total = len(data)

    # 字段完整率统计
    fields_to_check = ['asin', 'title', 'price', 'rating', 'review_count', 'rank', 'image_url']
    field_stats = {}
    missing_records = {}

    for field in fields_to_check:
        missing = []
        for i, row in enumerate(data):
            val = row.get(field, '')
            if is_empty(val):
                missing.append({
                    'row': i + 2,  # CSV行号（+1表头+1从0开始）
                    'asin': row.get('asin', 'N/A'),
                    'rank': row.get('rank', 'N/A'),
                    'field': field,
                })
        field_stats[field] = {
            'filled': total - len(missing),
            'missing': len(missing),
            'rate': round((total - len(missing)) / total * 100, 1) if total > 0 else 0,
        }
        if missing:
            missing_records[field] = missing

    # ASIN唯一性检查
    asins = [row.get('asin', '').strip() for row in data if not is_empty(row.get('asin'))]
    duplicate_asins = list(set([a for a in asins if asins.count(a) > 1]))

    # 排名连续性检查
    ranks = []
    for row in data:
        try:
            r = int(row.get('rank', '0'))
            if 1 <= r <= 100:
                ranks.append(r)
        except (ValueError, TypeError):
            pass
    missing_ranks = [r for r in range(1, 101) if r not in ranks]
    duplicate_ranks = list(set([r for r in ranks if ranks.count(r) > 1]))

    # 综合判定
    issues = []
    if require_100:
        # 严格模式：必须正好100条
        if total != 100:
            issues.append(f"[严格模式] 记录数不是100: {total}条 (必须=100)")
        if field_stats['asin']['missing'] > 0:
            issues.append(f"[严格模式] ASIN缺失: {field_stats['asin']['missing']}条 (必须100%)")
        if missing_ranks:
            issues.append(f"[严格模式] 排名断号: {len(missing_ranks)}个 (必须1-100连续，缺失: {missing_ranks[:10]}{'...' if len(missing_ranks)>10 else ''})")
        if duplicate_ranks:
            issues.append(f"[严格模式] 排名重复: {len(duplicate_ranks)}个 (排名必须唯一)")
    else:
        if total < min_count:
            issues.append(f"记录数不足: {total}条 (目标≥{min_count}条)")
        if field_stats['asin']['missing'] > 0:
            issues.append(f"ASIN缺失: {field_stats['asin']['missing']}条")
    if field_stats['title']['rate'] < 98:
        issues.append(f"标题完整率低: {field_stats['title']['rate']}% (目标≥98%)")
    if field_stats['price']['rate'] < 90:
        issues.append(f"价格完整率低: {field_stats['price']['rate']}% (目标≥90%)")
    if field_stats['rating']['rate'] < 85:
        issues.append(f"评分完整率低: {field_stats['rating']['rate']}% (目标≥85%)")
    if field_stats['review_count']['rate'] < 85:
        issues.append(f"评论数完整率低: {field_stats['review_count']['rate']}% (目标≥85%)")
    if duplicate_asins:
        issues.append(f"重复ASIN: {len(duplicate_asins)}个")
    if not require_100 and missing_ranks:
        issues.append(f"排名断号: {len(missing_ranks)}个 (缺失: {missing_ranks[:10]}{'...' if len(missing_ranks)>10 else ''})")

    passed = len(issues) == 0

    return {
        'total': total,
        'field_stats': field_stats,
        'missing_records': missing_records,
        'duplicate_asins': duplicate_asins,
        'missing_ranks': missing_ranks,
        'duplicate_ranks': duplicate_ranks,
        'issues': issues,
        'passed': passed,
    }


def print_report(result):
    """打印校验报告"""
    print("=" * 60)
    print("Amazon BSR 采集数据校验报告")
    print("=" * 60)

    print(f"\n【总记录数】 {result['total']} 条")

    print(f"\n【字段完整率】")
    for field, stats in result['field_stats'].items():
        bar = '█' * int(stats['rate'] / 5) + '░' * (20 - int(stats['rate'] / 5))
        status = '✓' if stats['rate'] >= 85 else '✗'
        print(f"  {status} {field:15s} {stats['filled']:3d}/{result['total']:3d}  {stats['rate']:5.1f}%  {bar}")

    if result['duplicate_asins']:
        print(f"\n【重复ASIN】 {len(result['duplicate_asins'])}个: {', '.join(result['duplicate_asins'][:5])}")

    if result['missing_ranks']:
        print(f"\n【排名断号】 {len(result['missing_ranks'])}个: {result['missing_ranks'][:15]}{'...' if len(result['missing_ranks'])>15 else ''}")

    # 缺失字段详情
    missing = result['missing_records']
    if missing:
        print(f"\n【缺失字段详情】")
        for field, records in missing.items():
            print(f"\n  缺失 {field} 的ASIN ({len(records)}个):")
            for rec in records[:10]:
                print(f"    - ASIN: {rec['asin']}, 排名: #{rec['rank']}, CSV行: {rec['row']}")
            if len(records) > 10:
                print(f"    ... 还有 {len(records)-10} 个")

    print(f"\n【校验结果】")
    if result['passed']:
        print("  ✓ 全部通过，数据质量合格")
    else:
        print("  ✗ 存在问题，建议补采：")
        for issue in result['issues']:
            print(f"    - {issue}")

    print("=" * 60)
    return result['passed']


def main():
    parser = argparse.ArgumentParser(description='Amazon BSR采集数据校验')
    parser.add_argument('--data', required=True, help='BSR CSV文件路径')
    parser.add_argument('--min-count', type=int, default=95, help='最低记录数（默认95）')
    parser.add_argument('--require-100', action='store_true', help='严格模式：必须正好100条且排名1-100连续')
    parser.add_argument('--output', help='输出校验结果JSON路径（可选）')
    args = parser.parse_args()

    data = load_csv(args.data)
    result = validate(data, args.min_count, require_100=args.require_100)
    passed = print_report(result)

    if args.output:
        import json
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"\n校验结果已保存: {args.output}")

    sys.exit(0 if passed else 1)


if __name__ == '__main__':
    main()
