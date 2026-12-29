#!/usr/bin/env python3
"""
Amazon BSR 变狗跟踪表维护脚本

两种运行模式：
模式A - 用当天BSR数据更新跟踪表：
    python update_tracking.py --today today.csv --tracking tracking.csv --date 2026-09-11 --track-days 7 --output tracking.csv

模式B - 用变狗检测结果更新跟踪表：
    python update_tracking.py --tracking tracking.csv --check-results results.csv --date 2026-09-11 --output tracking.csv
"""

import argparse
import csv
import os
import sys
from datetime import datetime, timedelta


TRACKING_FIELDS = [
    'asin', 'title', 'image_url', 'site',
    'first_seen_date', 'first_seen_rank',
    'last_seen_date', 'last_seen_rank',
    'dropped_date', 'status',
    'dead_check_date', 'dead_confirmed_date',
    'track_expiry_date', 'note',
]


def parse_date(date_str):
    """解析日期字符串，支持 YYYY-MM-DD 和 YYYYMMDD"""
    date_str = str(date_str).strip()
    for fmt in ('%Y-%m-%d', '%Y%m%d', '%Y/%m/%d'):
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"无法解析日期: {date_str}")


def load_tracking(filepath):
    """加载变狗跟踪表，返回以ASIN为key的字典"""
    if not filepath or not os.path.exists(filepath):
        return {}

    data = {}
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            asin = row.get('asin', '').strip()
            if not asin:
                continue
            data[asin] = {k: row.get(k, '').strip() for k in TRACKING_FIELDS}
    return data


def save_tracking(filepath, tracking_data):
    """保存变狗跟踪表"""
    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    # 按状态排序：active > tracking > dead > expired，同状态按last_seen_date降序
    status_order = {'active': 0, 'tracking': 1, 'dead': 2, 'expired': 3}
    items = sorted(
        tracking_data.values(),
        key=lambda x: (status_order.get(x.get('status', ''), 9), x.get('last_seen_date', '')),
        reverse=False,
    )
    # active和tracking按last_seen降序，dead和expired按确认日期降序
    items.sort(key=lambda x: (
        status_order.get(x.get('status', ''), 9),
        x.get('dead_confirmed_date') or x.get('last_seen_date', '')
    ), reverse=False)
    # 重新精细排序
    def sort_key(item):
        s = status_order.get(item.get('status', ''), 9)
        date_val = item.get('last_seen_date', '')
        if item.get('status') == 'dead':
            date_val = item.get('dead_confirmed_date', '')
        return (s, date_val)
    items.sort(key=sort_key, reverse=True)
    items.sort(key=lambda x: status_order.get(x.get('status', ''), 9))

    with open(filepath, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=TRACKING_FIELDS)
        writer.writeheader()
        for item in items:
            writer.writerow({k: item.get(k, '') for k in TRACKING_FIELDS})


def load_bsr_csv(filepath):
    """加载当天BSR CSV，返回以ASIN为key的字典"""
    if not os.path.exists(filepath):
        print(f"错误: 文件不存在 {filepath}", file=sys.stderr)
        sys.exit(1)

    data = {}
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            asin = row.get('asin', '').strip()
            if not asin:
                continue
            data[asin] = {
                'asin': asin,
                'title': row.get('title', ''),
                'image_url': row.get('image_url', ''),
                'rank': row.get('rank', ''),
                'date': row.get('date', ''),
            }
    return data


def load_check_results(filepath):
    """加载变狗检测结果CSV"""
    if not os.path.exists(filepath):
        print(f"错误: 检测结果文件不存在 {filepath}", file=sys.stderr)
        sys.exit(1)

    results = {}
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            asin = row.get('asin', '').strip()
            if not asin:
                continue
            is_dead = row.get('is_dead', '').strip().lower() in ('true', '1', 'yes', 'y')
            results[asin] = {
                'asin': asin,
                'is_dead': is_dead,
                'check_date': row.get('check_date', ''),
                'note': row.get('note', ''),
            }
    return results


def update_with_bsr(tracking_data, bsr_data, today_str, track_days, site_code='US'):
    """用当天BSR数据更新跟踪表，返回(更新后的数据, 待检查ASIN列表)"""
    today = parse_date(today_str)
    today_bsr_asins = set(bsr_data.keys())

    # 1. 处理当天在榜的ASIN
    for asin, bsr_item in bsr_data.items():
        if asin in tracking_data:
            item = tracking_data[asin]
            # 更新最后出现信息
            item['last_seen_date'] = today_str
            item['last_seen_rank'] = bsr_item['rank']
            # 如果之前是tracking或expired，重新在榜则恢复active
            if item['status'] in ('tracking', 'expired'):
                item['status'] = 'active'
                item['dropped_date'] = ''
                item['track_expiry_date'] = ''
                item['note'] = (item.get('note', '') + f' 于{today_str}重回BSR').strip()
        else:
            # 新ASIN
            tracking_data[asin] = {
                'asin': asin,
                'title': bsr_item['title'],
                'image_url': bsr_item['image_url'],
                'site': site_code,
                'first_seen_date': today_str,
                'first_seen_rank': bsr_item['rank'],
                'last_seen_date': today_str,
                'last_seen_rank': bsr_item['rank'],
                'dropped_date': '',
                'status': 'active',
                'dead_check_date': '',
                'dead_confirmed_date': '',
                'track_expiry_date': '',
                'note': '',
            }

    # 2. 处理之前active但今天不在榜的ASIN → 转为tracking
    for asin, item in tracking_data.items():
        if item['status'] == 'active' and asin not in today_bsr_asins:
            item['status'] = 'tracking'
            item['dropped_date'] = today_str
            expiry = today + timedelta(days=track_days)
            item['track_expiry_date'] = expiry.strftime('%Y-%m-%d')
            item['note'] = (item.get('note', '') + f' 于{today_str}掉出BSR').strip()

    # 3. 检查tracking状态的ASIN是否超期
    for asin, item in tracking_data.items():
        if item['status'] == 'tracking' and item.get('track_expiry_date'):
            try:
                expiry = parse_date(item['track_expiry_date'])
                if today >= expiry:
                    item['status'] = 'expired'
                    item['note'] = (item.get('note', '') + f' 于{today_str}跟踪期满未变狗，停止跟踪').strip()
            except ValueError:
                pass

    # 4. 收集待检查的ASIN（tracking状态，且今天未检查过）
    to_check = []
    for asin, item in tracking_data.items():
        if item['status'] == 'tracking':
            last_check = item.get('dead_check_date', '')
            if last_check != today_str:
                to_check.append({
                    'asin': asin,
                    'title': item.get('title', ''),
                    'image_url': item.get('image_url', ''),
                    'dropped_date': item.get('dropped_date', ''),
                    'last_seen_rank': item.get('last_seen_rank', ''),
                    'track_expiry_date': item.get('track_expiry_date', ''),
                })

    to_check.sort(key=lambda x: x.get('dropped_date', ''))
    return tracking_data, to_check


def update_with_check_results(tracking_data, check_results, today_str):
    """用变狗检测结果更新跟踪表"""
    today = parse_date(today_str)

    for asin, result in check_results.items():
        if asin not in tracking_data:
            print(f"警告: ASIN {asin} 不在跟踪表中，跳过", file=sys.stderr)
            continue

        item = tracking_data[asin]
        check_date = result.get('check_date') or today_str

        if result['is_dead']:
            item['status'] = 'dead'
            item['dead_check_date'] = check_date
            item['dead_confirmed_date'] = check_date
            note = result.get('note', '')
            item['note'] = (item.get('note', '') + f' 于{check_date}确认变狗' + (f'({note})' if note else '')).strip()
        else:
            item['dead_check_date'] = check_date
            # 未变狗，检查是否超期
            if item.get('track_expiry_date'):
                try:
                    expiry = parse_date(item['track_expiry_date'])
                    if today >= expiry:
                        item['status'] = 'expired'
                        item['note'] = (item.get('note', '') + f' 于{check_date}跟踪期满未变狗，停止跟踪').strip()
                except ValueError:
                    pass

    return tracking_data


def print_summary(tracking_data, to_check=None):
    """打印跟踪表摘要"""
    counts = {'active': 0, 'tracking': 0, 'dead': 0, 'expired': 0}
    for item in tracking_data.values():
        s = item.get('status', '')
        if s in counts:
            counts[s] += 1

    print(f"\n=== 变狗跟踪表摘要 ===")
    print(f"  在榜(active): {counts['active']}")
    print(f"  跟踪中(tracking): {counts['tracking']}")
    print(f"  已变狗(dead): {counts['dead']}")
    print(f"  已过期(expired): {counts['expired']}")
    print(f"  总计: {len(tracking_data)}")

    if to_check is not None:
        print(f"\n=== 待检查变狗的ASIN ({len(to_check)}个) ===")
        for item in to_check:
            print(f"  {item['asin']} | 掉出日期: {item['dropped_date']} | 最后排名: #{item['last_seen_rank']} | 截止: {item['track_expiry_date']}")


def main():
    parser = argparse.ArgumentParser(description='亚马逊BSR变狗跟踪表维护脚本')
    parser.add_argument('--today', help='当天BSR CSV文件路径（模式A）')
    parser.add_argument('--tracking', required=True, help='变狗跟踪表CSV文件路径（读取+输出）')
    parser.add_argument('--check-results', help='变狗检测结果CSV文件路径（模式B）')
    parser.add_argument('--date', help='当前日期 YYYY-MM-DD（默认今天）')
    parser.add_argument('--track-days', type=int, default=7, help='跟踪期限天数（默认7）')
    parser.add_argument('--site', default='US', help='站点代码: US/UK/DE/FR/IT/ES/JP/CA/AU/IN/MX/BR (默认US)')
    parser.add_argument('--output', help='输出跟踪表路径（默认覆盖--tracking）')
    args = parser.parse_args()

    if not args.today and not args.check_results:
        print("错误: 必须指定 --today 或 --check-results 之一", file=sys.stderr)
        sys.exit(1)

    today_str = args.date or datetime.now().strftime('%Y-%m-%d')
    output_path = args.output or args.tracking
    site_code = args.site.upper()

    # 加载现有跟踪表
    tracking_data = load_tracking(args.tracking)
    print(f"加载跟踪表: {args.tracking} ({len(tracking_data)}条记录)")

    to_check = None

    if args.today:
        # 模式A：用BSR数据更新
        bsr_data = load_bsr_csv(args.today)
        print(f"加载当天BSR数据: {args.today} ({len(bsr_data)}条)")
        tracking_data, to_check = update_with_bsr(tracking_data, bsr_data, today_str, args.track_days, site_code)

    if args.check_results:
        # 模式B：用检测结果更新
        check_results = load_check_results(args.check_results)
        print(f"加载变狗检测结果: {args.check_results} ({len(check_results)}条)")
        tracking_data = update_with_check_results(tracking_data, check_results, today_str)

    # 保存
    save_tracking(output_path, tracking_data)
    print(f"跟踪表已保存: {output_path}")

    print_summary(tracking_data, to_check)

    # 如果有待检查列表，输出到文件
    if to_check:
        check_list_path = os.path.join(os.path.dirname(output_path), f'to_check_{today_str.replace("-", "")}.csv')
        with open(check_list_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['asin', 'title', 'image_url', 'dropped_date', 'last_seen_rank', 'track_expiry_date'])
            writer.writeheader()
            for item in to_check:
                writer.writerow(item)
        print(f"\n待检查列表已保存: {check_list_path}")


if __name__ == '__main__':
    main()
