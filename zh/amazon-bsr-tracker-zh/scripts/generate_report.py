#!/usr/bin/env python3
"""
Amazon BSR 每日简报生成脚本
支持三种形式：A(极简文本) / B(Markdown表格) / C(卡片富文本)

用法:
    python generate_report.py --diff diff.json --tracking dead_tracking.csv \
        --format A --site US --category "Kitchen > Water Bottles" \
        --date 2026-09-11 --dashboard-url "https://..." --output report.txt
"""

import argparse
import csv
import json
import os
import sys
from datetime import datetime


def load_json(filepath):
    if not filepath or not os.path.exists(filepath):
        return None
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_tracking(filepath):
    if not filepath or not os.path.exists(filepath):
        return []
    data = []
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append(row)
    return data


def get_today_dead(tracking_data, today_str):
    """获取今天确认变狗的ASIN"""
    dead = []
    for item in tracking_data:
        if item.get('status') == 'dead' and item.get('dead_confirmed_date') == today_str:
            dead.append(item)
    return dead


def short_title(title, max_len=30):
    """截断标题"""
    if not title:
        return ''
    title = str(title).strip()
    return title[:max_len] + '...' if len(title) > max_len else title


# ==================== 形式A：极简文本版 ====================

def generate_format_a(diff_data, tracking_data, site, category, date_str, dashboard_url):
    lines = []
    lines.append(f"📊 BSR日报 | {date_str} | {category}({site})")
    lines.append("")

    if diff_data:
        s = diff_data.get('summary', {})

        new = diff_data.get('new_entries', [])
        if new:
            items = ' | '.join([f"#{x['rank']} {short_title(x.get('title',''), 20)}" for x in new[:5]])
            lines.append(f"🆕 新上榜({len(new)}): {items}")

        dropped = diff_data.get('dropped', [])
        if dropped:
            items = ' | '.join([f"昨#{x.get('prev_rank','?')} {short_title(x.get('title',''), 20)}" for x in dropped[:5]])
            lines.append(f"📉 落榜({len(dropped)}): {items}")

        risers = diff_data.get('risers', [])
        if risers:
            items = ' | '.join([f"{short_title(x.get('title',''), 15)} ↑{x['rank_change']}→#{x['rank']}" for x in risers[:5]])
            lines.append(f"📈 上升({len(risers)}): {items}")

        fallers = diff_data.get('fallers', [])
        if fallers:
            items = ' | '.join([f"{short_title(x.get('title',''), 15)} ↓{abs(x['rank_change'])}→#{x['rank']}" for x in fallers[:5]])
            lines.append(f"📉 下降({len(fallers)}): {items}")

    today_dead = get_today_dead(tracking_data, date_str)
    if today_dead:
        items = ' | '.join([f"{x['asin']}(昨#{x.get('last_seen_rank','?')})" for x in today_dead[:5]])
        lines.append(f"💀 变狗({len(today_dead)}): {items}")

    if not any([diff_data.get('new_entries'), diff_data.get('dropped'),
                diff_data.get('risers'), diff_data.get('fallers'), today_dead]):
        lines.append("今日无显著变动")

    lines.append("")
    if dashboard_url:
        lines.append(f"👉 完整看板: {dashboard_url}")
    else:
        lines.append("👉 完整看板见本地HTML文件")

    return '\n'.join(lines)


# ==================== 形式B：Markdown表格版 ====================

def generate_format_b(diff_data, tracking_data, site, category, date_str, dashboard_url):
    lines = []
    lines.append(f"### 📊 BSR 每日简报 — {date_str}")
    lines.append(f"**类目**：{category} | **站点**：{site} | **阈值**：{diff_data.get('threshold', 10) if diff_data else 10}名")
    lines.append("")

    if diff_data:
        new = diff_data.get('new_entries', [])
        if new:
            lines.append(f"#### 🆕 新上榜（{len(new)}个）")
            lines.append("| 排名 | ASIN | 标题 | 价格 | 评分 | 评论数 |")
            lines.append("|------|------|------|------|------|--------|")
            for x in new[:10]:
                lines.append(f"| #{x['rank']} | {x['asin']} | {short_title(x.get('title',''), 35)} | {x.get('price','')} | {x.get('rating','')} | {x.get('review_count','')} |")
            lines.append("")

        dropped = diff_data.get('dropped', [])
        if dropped:
            lines.append(f"#### 📤 落榜（{len(dropped)}个）")
            lines.append("| 昨日排名 | ASIN | 标题 | 价格 | 评分 |")
            lines.append("|----------|------|------|------|------|")
            for x in dropped[:10]:
                lines.append(f"| #{x.get('prev_rank','?')} | {x['asin']} | {short_title(x.get('title',''), 35)} | {x.get('price','')} | {x.get('rating','')} |")
            lines.append("")

        risers = diff_data.get('risers', [])
        if risers:
            lines.append(f"#### 📈 上升显著（{len(risers)}个）")
            lines.append("| 今日排名 | ASIN | 标题 | 变动 | 价格 |")
            lines.append("|----------|------|------|------|------|")
            for x in risers[:10]:
                lines.append(f"| #{x['rank']} | {x['asin']} | {short_title(x.get('title',''), 35)} | ↑{x['rank_change']} | {x.get('price','')} |")
            lines.append("")

        fallers = diff_data.get('fallers', [])
        if fallers:
            lines.append(f"#### 📉 下降显著（{len(fallers)}个）")
            lines.append("| 今日排名 | ASIN | 标题 | 变动 | 价格 |")
            lines.append("|----------|------|------|------|------|")
            for x in fallers[:10]:
                lines.append(f"| #{x['rank']} | {x['asin']} | {short_title(x.get('title',''), 35)} | ↓{abs(x['rank_change'])} | {x.get('price','')} |")
            lines.append("")

    today_dead = get_today_dead(tracking_data, date_str)
    if today_dead:
        lines.append(f"#### 💀 今日变狗（{len(today_dead)}个）")
        lines.append("| ASIN | 最后排名 | 掉出日期 | 变狗确认 |")
        lines.append("|------|----------|----------|----------|")
        for x in today_dead[:10]:
            lines.append(f"| {x['asin']} | #{x.get('last_seen_rank','?')} | {x.get('dropped_date','')} | {x.get('dead_confirmed_date','')} |")
        lines.append("")

    if not any([diff_data and diff_data.get('new_entries'), diff_data and diff_data.get('dropped'),
                diff_data and diff_data.get('risers'), diff_data and diff_data.get('fallers'), today_dead]):
        lines.append("今日无显著变动 🎉")
        lines.append("")

    if dashboard_url:
        lines.append(f"[🔗 查看完整HTML看板]({dashboard_url})")
    else:
        lines.append("🔗 完整看板见本地HTML文件")

    return '\n'.join(lines)


# ==================== 形式C：卡片富文本版 ====================

def generate_format_c(diff_data, tracking_data, site, category, date_str, dashboard_url):
    lines = []
    lines.append(f"> ## 📊 Amazon BSR 每日简报")
    lines.append(f"> **{date_str}** · {category} · {site}站")
    lines.append("> ")
    lines.append("> ━━━━━━━━━━━━━━━━━━━")
    lines.append("> ")

    if diff_data:
        new = diff_data.get('new_entries', [])
        if new:
            lines.append(f"> ### 🆕 新上榜 ×{len(new)}")
            for x in new[:5]:
                lines.append(f"> ┃ **#{x['rank']}** {short_title(x.get('title',''), 30)}")
                lines.append(f"> ┃ 💰 {x.get('price','')} ⭐ {x.get('rating','')} 💬 {x.get('review_count','')}")
                lines.append("> ┃")
            lines.append("> ")
            lines.append("> ━━━━━━━━━━━━━━━━━━━")
            lines.append("> ")

        risers = diff_data.get('risers', [])
        if risers:
            lines.append(f"> ### 📈 上升显著 ×{len(risers)}")
            for x in risers[:5]:
                lines.append(f"> 🔺 **{short_title(x.get('title',''), 25)}** ↑{x['rank_change']}名 → #{x['rank']} | {x.get('price','')}")
            lines.append("> ")

        fallers = diff_data.get('fallers', [])
        if fallers:
            lines.append(f"> ### 📉 下降显著 ×{len(fallers)}")
            for x in fallers[:5]:
                lines.append(f"> 🔻 **{short_title(x.get('title',''), 25)}** ↓{abs(x['rank_change'])}名 → #{x['rank']} | {x.get('price','')}")
            lines.append("> ")
            lines.append("> ━━━━━━━━━━━━━━━━━━━")
            lines.append("> ")

        dropped = diff_data.get('dropped', [])
        if dropped:
            lines.append(f"> ### 📤 落榜 ×{len(dropped)}")
            for x in dropped[:5]:
                lines.append(f"> ┃ 昨#{x.get('prev_rank','?')} {short_title(x.get('title',''), 25)} ({x.get('price','')})")
            lines.append("> ")

    today_dead = get_today_dead(tracking_data, date_str)
    if today_dead:
        lines.append(f"> ### 💀 今日变狗 ×{len(today_dead)}")
        for x in today_dead[:5]:
            lines.append(f"> ┃ {x['asin']} 最后#{x.get('last_seen_rank','?')} · 确认{x.get('dead_confirmed_date','')}")
        lines.append("> ")

    if not any([diff_data and diff_data.get('new_entries'), diff_data and diff_data.get('dropped'),
                diff_data and diff_data.get('risers'), diff_data and diff_data.get('fallers'), today_dead]):
        lines.append("> ### ✅ 今日无显著变动")
        lines.append("> ")

    lines.append("> ━━━━━━━━━━━━━━━━━━━")
    if dashboard_url:
        lines.append(f"> [🔗 点击查看完整看板]({dashboard_url})")
    else:
        lines.append("> 🔗 完整看板见本地HTML文件")

    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description='生成Amazon BSR每日简报')
    parser.add_argument('--diff', help='对比结果JSON文件路径')
    parser.add_argument('--tracking', help='变狗跟踪表CSV文件路径')
    parser.add_argument('--format', choices=['A', 'B', 'C'], default='A', help='简报形式: A极简文本/B Markdown表格/C卡片富文本')
    parser.add_argument('--site', default='US', help='站点代码')
    parser.add_argument('--category', default='未知类目', help='类目名称')
    parser.add_argument('--date', help='日期 YYYY-MM-DD（默认今天）')
    parser.add_argument('--dashboard-url', help='HTML看板公开链接（可选）')
    parser.add_argument('--output', help='输出简报文件路径（可选，默认打印到stdout）')
    args = parser.parse_args()

    date_str = args.date or datetime.now().strftime('%Y-%m-%d')
    diff_data = load_json(args.diff)
    tracking_data = load_tracking(args.tracking)

    if args.format == 'A':
        report = generate_format_a(diff_data, tracking_data, args.site, args.category, date_str, args.dashboard_url)
    elif args.format == 'B':
        report = generate_format_b(diff_data, tracking_data, args.site, args.category, date_str, args.dashboard_url)
    else:
        report = generate_format_c(diff_data, tracking_data, args.site, args.category, date_str, args.dashboard_url)

    if args.output:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"简报已保存: {args.output}")
    else:
        print(report)

    # 统计
    if diff_data:
        s = diff_data.get('summary', {})
        print(f"\n--- 简报统计 ---", file=sys.stderr)
        print(f"形式: {args.format}, 新上榜:{s.get('new_count',0)}, 落榜:{s.get('dropped_count',0)}, 上升:{s.get('riser_count',0)}, 下降:{s.get('faller_count',0)}", file=sys.stderr)
        print(f"今日变狗: {len(get_today_dead(tracking_data, date_str))}", file=sys.stderr)


if __name__ == '__main__':
    main()
