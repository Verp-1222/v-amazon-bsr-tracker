#!/usr/bin/env python3
"""
Amazon BSR HTML看板生成脚本（双标签页版）
标签页1: BSR榜单变动
标签页2: 变狗商品

用法:
    python generate_dashboard.py --data today.csv --diff diff.json --tracking dead_tracking.csv --output dashboard.html
    python generate_dashboard.py --data today.csv --output dashboard.html  (无对比/无跟踪数据时)
"""

import argparse
import csv
import json
import os
import sys
from datetime import datetime


# 站点映射表：代码 -> (域名, 货币代码, 货币符号, 站点名称)
SITE_MAP = {
    # 美洲
    'US': ('amazon.com', 'USD', '$', '美国站'),
    'CA': ('amazon.ca', 'CAD', '$', '加拿大站'),
    'MX': ('amazon.com.mx', 'MXN', '$', '墨西哥站'),
    'BR': ('amazon.com.br', 'BRL', 'R$', '巴西站'),
    # 欧洲
    'UK': ('amazon.co.uk', 'GBP', '£', '英国站'),
    'DE': ('amazon.de', 'EUR', '€', '德国站'),
    'FR': ('amazon.fr', 'EUR', '€', '法国站'),
    'IT': ('amazon.it', 'EUR', '€', '意大利站'),
    'ES': ('amazon.es', 'EUR', '€', '西班牙站'),
    'NL': ('amazon.nl', 'EUR', '€', '荷兰站'),
    'SE': ('amazon.se', 'SEK', 'kr', '瑞典站'),
    'PL': ('amazon.pl', 'PLN', 'zł', '波兰站'),
    'BE': ('amazon.com.be', 'EUR', '€', '比利时站'),
    'TR': ('amazon.com.tr', 'TRY', '₺', '土耳其站'),
    # 亚太/中东/非洲
    'JP': ('amazon.co.jp', 'JPY', '¥', '日本站'),
    'AU': ('amazon.com.au', 'AUD', '$', '澳大利亚站'),
    'IN': ('amazon.in', 'INR', '₹', '印度站'),
    'SG': ('amazon.sg', 'SGD', '$', '新加坡站'),
    'AE': ('amazon.ae', 'AED', 'د.إ', '阿联酋站'),
    'SA': ('amazon.sa', 'SAR', '﷼', '沙特站'),
    'ZA': ('amazon.co.za', 'ZAR', 'R', '南非站'),
}


def get_site_info(site_code):
    """根据站点代码获取站点信息，默认US"""
    code = (site_code or 'US').upper()
    return SITE_MAP.get(code, SITE_MAP['US'])


def build_product_url(asin, site_code='US'):
    """根据站点构建商品详情页链接"""
    domain, _, _, _ = get_site_info(site_code)
    return f"https://www.{domain}/dp/{asin}" if asin else '#'


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Amazon BSR 榜单追踪 - {category}</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    font-family: "Amazon Ember", Arial, sans-serif;
    background: #f3f3f3;
    color: #0f1111;
  }}
  .header {{
    background: linear-gradient(135deg, #232f3e 0%, #37475a 100%);
    color: #fff;
    padding: 24px 40px;
  }}
  .header h1 {{ font-size: 24px; font-weight: 700; margin-bottom: 4px; }}
  .header .meta {{ font-size: 14px; color: #ccc; }}

  /* 主标签页 */
  .main-tabs {{
    display: flex;
    background: #37475a;
    padding: 0 40px;
  }}
  .main-tab {{
    padding: 14px 28px;
    color: #ccc;
    cursor: pointer;
    font-size: 15px;
    font-weight: 500;
    border-bottom: 3px solid transparent;
    transition: all 0.2s;
  }}
  .main-tab:hover {{ color: #fff; background: rgba(255,255,255,0.05); }}
  .main-tab.active {{
    color: #fff;
    border-bottom-color: #ff9900;
    font-weight: 700;
    background: rgba(255,255,255,0.08);
  }}
  .main-tab .tab-icon {{ margin-right: 6px; }}
  .main-content {{ display: none; }}
  .main-content.active {{ display: block; }}

  /* 统计栏 */
  .stats-bar {{
    display: flex;
    gap: 16px;
    padding: 16px 40px;
    background: #fff;
    border-bottom: 1px solid #ddd;
    flex-wrap: wrap;
  }}
  .stat-card {{
    flex: 1; min-width: 120px; padding: 12px 16px;
    border-radius: 8px; text-align: center;
  }}
  .stat-card .num {{ font-size: 26px; font-weight: 700; }}
  .stat-card .label {{ font-size: 12px; color: #555; margin-top: 2px; }}
  .stat-new {{ background: #e8f5e9; }} .stat-new .num {{ color: #2e7d32; }}
  .stat-drop {{ background: #ffebee; }} .stat-drop .num {{ color: #c62828; }}
  .stat-rise {{ background: #e3f2fd; }} .stat-rise .num {{ color: #1565c0; }}
  .stat-fall {{ background: #fff3e0; }} .stat-fall .num {{ color: #e65100; }}
  .stat-total {{ background: #f3e5f5; }} .stat-total .num {{ color: #6a1b9a; }}
  .stat-dead {{ background: #fce4ec; }} .stat-dead .num {{ color: #880e4f; }}
  .stat-tracking {{ background: #e0f7fa; }} .stat-tracking .num {{ color: #006064; }}
  .stat-expired {{ background: #eceff1; }} .stat-expired .num {{ color: #455a64; }}

  /* 子筛选标签 */
  .sub-tabs {{
    display: flex; gap: 0; padding: 0 40px;
    background: #fff; border-bottom: 2px solid #ddd;
  }}
  .sub-tab {{
    padding: 10px 18px; cursor: pointer; font-size: 13px;
    font-weight: 500; color: #555;
    border-bottom: 3px solid transparent; transition: all 0.2s;
  }}
  .sub-tab:hover {{ color: #0f1111; background: #f9f9f9; }}
  .sub-tab.active {{ color: #cc6600; border-bottom-color: #cc6600; font-weight: 700; }}
  .sub-tab .badge {{
    display: inline-block; background: #cc6600; color: #fff;
    font-size: 11px; padding: 1px 6px; border-radius: 8px; margin-left: 4px;
  }}

  /* 商品网格 */
  .grid {{
    display: grid; grid-template-columns: repeat(4, 1fr);
    gap: 0; padding: 20px 40px; max-width: 1600px; margin: 0 auto;
  }}
  @media (max-width: 1200px) {{ .grid {{ grid-template-columns: repeat(3, 1fr); }} }}
  @media (max-width: 900px) {{ .grid {{ grid-template-columns: repeat(2, 1fr); }} }}
  @media (max-width: 600px) {{ .grid {{ grid-template-columns: 1fr; }} }}

  .product-card {{
    background: #fff; border: 1px solid #e7e7e7;
    padding: 20px 16px 16px; position: relative;
    transition: box-shadow 0.2s;
  }}
  .product-card:hover {{ box-shadow: 0 2px 12px rgba(0,0,0,0.12); z-index: 1; }}

  /* 变狗卡片特殊样式 */
  .product-card.dead-card {{
    background: #fafafa; border: 2px solid #c62828;
  }}
  .product-card.dead-card .product-image {{ filter: grayscale(100%); opacity: 0.7; }}
  .product-card.dead-card .product-title {{ color: #888; text-decoration: line-through; }}

  .rank-badge {{
    position: absolute; top: 0; left: 0;
    background: #cc6600; color: #fff;
    font-size: 14px; font-weight: 700;
    padding: 4px 10px; border-radius: 0 0 6px 0;
  }}
  .change-badge {{
    position: absolute; top: 8px; right: 8px;
    font-size: 11px; font-weight: 700;
    padding: 3px 8px; border-radius: 4px;
  }}
  .change-new {{ background: #2e7d32; color: #fff; }}
  .change-riser {{ background: #1565c0; color: #fff; }}
  .change-faller {{ background: #c62828; color: #fff; }}
  .change-dropped {{ background: #616161; color: #fff; }}
  .change-variation {{ background: #6a1b9a; color: #fff; }}
  .change-variation-out {{ background: #e65100; color: #fff; }}
  .change-dead {{ background: #880e4f; color: #fff; }}
  .change-tracking {{ background: #006064; color: #fff; }}
  .change-expired {{ background: #455a64; color: #fff; }}
  .parent-row {{ font-family: monospace; font-size: 10px; color: #6a1b9a; background: #f3e5f5; padding: 2px 6px; border-radius: 3px; display: inline-block; }}
  .parent-code {{ font-weight: 600; }}

  .product-image {{
    width: 100%; height: 180px; object-fit: contain; margin-bottom: 10px;
  }}
  .product-title {{
    font-size: 13px; line-height: 1.4; color: #0f1111;
    text-decoration: none;
    display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical;
    overflow: hidden; margin-bottom: 6px; min-height: 54px;
  }}
  .product-title:hover {{ color: #c7511f; text-decoration: underline; }}
  .rating-row {{
    display: flex; align-items: center; gap: 6px;
    margin-bottom: 4px; font-size: 12px;
  }}
  .stars {{ color: #ffa41c; font-size: 13px; letter-spacing: -1px; }}
  .review-count {{ color: #007185; text-decoration: none; }}
  .review-count:hover {{ color: #c7511f; text-decoration: underline; }}
  .price-row {{ font-size: 13px; color: #0f1111; }}
  .price {{ color: #cc6600; font-weight: 700; font-size: 16px; }}
  .meta-row {{ font-size: 11px; color: #888; margin-top: 4px; line-height: 1.5; }}
  .meta-row .label {{ color: #aaa; }}
  .asin-row {{ font-family: monospace; font-size: 10px; color: #999; background: #f7f7f7; padding: 2px 6px; border-radius: 3px; display: inline-block; }}
  .asin-code {{ color: #666; font-weight: 600; }}
  .no-data {{
    text-align: center; padding: 60px; color: #888;
    font-size: 16px; grid-column: 1 / -1;
  }}
  .footer {{
    text-align: center; padding: 20px; color: #888; font-size: 12px;
  }}
</style>
</head>
<body>

<div class="header">
  <h1>Amazon BSR 榜单追踪看板</h1>
  <div class="meta">站点: {site_name} ({site_code}) &nbsp;|&nbsp; 类目: {category} &nbsp;|&nbsp; 数据日期: {date} &nbsp;|&nbsp; 货币: {currency} &nbsp;|&nbsp; 变动阈值: {threshold}名 &nbsp;|&nbsp; 变狗跟踪期限: {track_days}天</div>
</div>

<!-- 主标签页 -->
<div class="main-tabs">
  <div class="main-tab active" data-main="bsr"><span class="tab-icon">📊</span>BSR榜单变动</div>
  <div class="main-tab" data-main="dead"><span class="tab-icon">⚠️</span>变狗商品</div>
</div>

<!-- ========== 标签页1: BSR榜单变动 ========== -->
<div class="main-content active" id="main-bsr">
  <div class="stats-bar">
    <div class="stat-card stat-total"><div class="num">{total_count}</div><div class="label">在榜商品总数</div></div>
    <div class="stat-card stat-new"><div class="num">{new_count}</div><div class="label">新上榜</div></div>
    <div class="stat-card stat-drop"><div class="num">{dropped_count}</div><div class="label">落榜</div></div>
    <div class="stat-card stat-rise"><div class="num">{riser_count}</div><div class="label">上升显著</div></div>
    <div class="stat-card stat-fall"><div class="num">{faller_count}</div><div class="label">下降显著</div></div>
  </div>
  <div class="sub-tabs" data-group="bsr">
    <div class="sub-tab active" data-filter="all">全部商品 <span class="badge">{total_count}</span></div>
    <div class="sub-tab" data-filter="new">新上榜 <span class="badge">{new_count}</span></div>
    <div class="sub-tab" data-filter="dropped">落榜 <span class="badge">{dropped_count}</span></div>
    <div class="sub-tab" data-filter="variation">变体替换 <span class="badge">{variation_count}</span></div>
    <div class="sub-tab" data-filter="riser">上升显著 <span class="badge">{riser_count}</span></div>
    <div class="sub-tab" data-filter="faller">下降显著 <span class="badge">{faller_count}</span></div>
  </div>
  <div class="grid" id="grid-bsr">
    {bsr_cards_html}
  </div>
</div>

<!-- ========== 标签页2: 变狗商品 ========== -->
<div class="main-content" id="main-dead">
  <div class="stats-bar">
    <div class="stat-card stat-dead"><div class="num">{dead_count}</div><div class="label">累计变狗</div></div>
    <div class="stat-card stat-tracking"><div class="num">{tracking_count}</div><div class="label">跟踪中</div></div>
    <div class="stat-card stat-expired"><div class="num">{expired_count}</div><div class="label">已停止跟踪</div></div>
    <div class="stat-card stat-new"><div class="num">{dead_recent_count}</div><div class="label">近7天变狗</div></div>
  </div>
  <div class="sub-tabs" data-group="dead">
    <div class="sub-tab active" data-filter="dead">全部变狗 <span class="badge">{dead_count}</span></div>
    <div class="sub-tab" data-filter="dead_recent">近7天变狗 <span class="badge">{dead_recent_count}</span></div>
    <div class="sub-tab" data-filter="tracking">跟踪中 <span class="badge">{tracking_count}</span></div>
    <div class="sub-tab" data-filter="expired">已停止跟踪 <span class="badge">{expired_count}</span></div>
  </div>
  <div class="grid" id="grid-dead">
    {dead_cards_html}
  </div>
</div>

<div class="footer">
  Amazon BSR Tracker &nbsp;|&nbsp; 生成时间: {gen_time} &nbsp;|&nbsp; 数据仅供参考
</div>

<script>
  // 主标签页切换
  document.querySelectorAll('.main-tab').forEach(tab => {{
    tab.addEventListener('click', () => {{
      document.querySelectorAll('.main-tab').forEach(t => t.classList.remove('active'));
      document.querySelectorAll('.main-content').forEach(c => c.classList.remove('active'));
      tab.classList.add('active');
      document.getElementById('main-' + tab.dataset.main).classList.add('active');
    }});
  }});

  // 子筛选标签（按组独立）
  document.querySelectorAll('.sub-tabs').forEach(tabGroup => {{
    const group = tabGroup.dataset.group;
    const grid = document.getElementById('grid-' + group);
    const tabs = tabGroup.querySelectorAll('.sub-tab');

    tabs.forEach(tab => {{
      tab.addEventListener('click', () => {{
        tabs.forEach(t => t.classList.remove('active'));
        tab.classList.add('active');
        const filter = tab.dataset.filter;

        grid.querySelectorAll('.product-card').forEach(card => {{
          const types = (card.dataset.type || '').split(' ');
          if (filter === 'all' || types.includes(filter)) {{
            card.style.display = '';
          }} else {{
            card.style.display = 'none';
          }}
        }});
      }});
    }});
  }});
</script>

</body>
</html>
"""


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


def render_stars(rating_str):
    try:
        rating = float(rating_str)
    except (ValueError, TypeError):
        return '<span class="stars">★★★★★</span>'
    full = int(rating)
    half = 1 if (rating - full) >= 0.5 else 0
    empty = 5 - full - half
    stars = '★' * full + ('⯨' if half else '') + '☆' * empty
    return f'<span class="stars" title="{rating}分">{stars}</span>'


def render_bsr_card(item, site_code='US'):
    """渲染BSR榜单变动标签页的商品卡片"""
    rank = item.get('rank', '')
    asin = item.get('asin', '')
    title = item.get('title', '').replace('"', '&quot;').replace('<', '&lt;').replace('>', '&gt;')
    price = item.get('price', '')
    rating = item.get('rating', '')
    review_count = item.get('review_count', '')
    image_url = item.get('image_url', '')
    prev_rank = item.get('prev_rank')
    rank_change = item.get('rank_change')
    change_type = item.get('change_type', 'unchanged')

    _, currency_code, currency_symbol, _ = get_site_info(site_code)
    product_url = build_product_url(asin, site_code)

    # 变动角标
    change_badge = ''
    if change_type == 'new':
        change_badge = '<div class="change-badge change-new">NEW</div>'
    elif change_type == 'variation_new':
        change_badge = '<div class="change-badge change-variation" title="同一父体下的变体替换">↔ VAR</div>'
    elif change_type == 'riser' and rank_change is not None:
        change_badge = f'<div class="change-badge change-riser">↑ {rank_change}</div>'
    elif change_type == 'faller' and rank_change is not None:
        change_badge = f'<div class="change-badge change-faller">↓ {abs(rank_change)}</div>'
    elif change_type == 'dropped':
        change_badge = '<div class="change-badge change-dropped">OUT</div>'
    elif change_type == 'variation_dropped':
        change_badge = '<div class="change-badge change-variation-out" title="被同一父体下的其他变体替换">↔ REPL</div>'

    # 卡片筛选类型（支持多类型）
    if change_type in ('variation_new', 'variation_dropped'):
        card_types = [change_type, 'variation']
    elif change_type in ('new', 'dropped', 'riser', 'faller'):
        card_types = [change_type]
    else:
        card_types = ['all']

    prev_rank_html = ''
    if prev_rank is not None and prev_rank != '':
        prev_rank_html = f'<div class="meta-row"><span class="label">昨日排名:</span> #{prev_rank}</div>'

    # 父体ASIN显示（变体替换时特别标注）
    parent_asin = item.get('parent_asin', '')
    parent_html = ''
    if parent_asin:
        var_pair = item.get('variation_pair_asin', '')
        pair_note = f' ↔ 配对:{var_pair}' if var_pair else ''
        parent_html = f'<div class="meta-row parent-row"><span class="label">父体:</span> <span class="parent-code">{parent_asin}</span>{pair_note}</div>'

    # ASIN显示（帮助区分同品牌不同尺寸的变体商品）
    asin_html = f'<div class="meta-row asin-row"><span class="label">ASIN:</span> <span class="asin-code">{asin}</span></div>' if asin else ''

    stars_html = render_stars(rating)

    if image_url:
        img_html = f'<img class="product-image" src="{image_url}" alt="{title[:50]}" loading="lazy" onerror="this.style.display=\'none\'">'
    else:
        img_html = '<div class="product-image" style="display:flex;align-items:center;justify-content:center;color:#999;background:#fafafa;font-size:12px;">无图片</div>'

    return f'''  <div class="product-card" data-type="{' '.join(card_types)}">
    <div class="rank-badge">#{rank}</div>
    {change_badge}
    {img_html}
    <a class="product-title" href="{product_url}" target="_blank">{title}</a>
    <div class="rating-row">{stars_html}<a class="review-count" href="{product_url}" target="_blank">{review_count}</a></div>
    <div class="price-row"><span class="price">{price}</span> <span class="currency-code" style="font-size:11px;color:#888;">{currency_code}</span></div>
    {prev_rank_html}
    {parent_html}
    {asin_html}
  </div>'''


def render_dead_card(item, site_code='US'):
    """渲染变狗商品标签页的卡片"""
    asin = item.get('asin', '')
    title = item.get('title', '').replace('"', '&quot;').replace('<', '&lt;').replace('>', '&gt;')
    image_url = item.get('image_url', '')
    status = item.get('status', '')
    last_seen_rank = item.get('last_seen_rank', '')
    last_seen_date = item.get('last_seen_date', '')
    dropped_date = item.get('dropped_date', '')
    dead_confirmed_date = item.get('dead_confirmed_date', '')
    track_expiry_date = item.get('track_expiry_date', '')
    first_seen_date = item.get('first_seen_date', '')

    product_url = build_product_url(asin, site_code)

    # 角标
    if status == 'dead':
        badge = '<div class="change-badge change-dead">DEAD</div>'
        card_class = 'dead-card'
    elif status == 'tracking':
        badge = '<div class="change-badge change-tracking">TRACKING</div>'
        card_class = ''
    else:
        badge = '<div class="change-badge change-expired">EXPIRED</div>'
        card_class = ''

    # 筛选类型
    card_types = [status]
    # 近7天变狗标记
    if status == 'dead' and dead_confirmed_date:
        try:
            from datetime import datetime as dt
            dead_date = dt.strptime(dead_confirmed_date, '%Y-%m-%d').date()
            today = dt.now().date()
            if (today - dead_date).days <= 7:
                card_types.append('dead_recent')
        except (ValueError, TypeError):
            pass

    if image_url:
        img_html = f'<img class="product-image" src="{image_url}" alt="{title[:50]}" loading="lazy" onerror="this.style.display=\'none\'">'
    else:
        img_html = '<div class="product-image" style="display:flex;align-items:center;justify-content:center;color:#999;background:#fafafa;font-size:12px;">无图片</div>'

    meta_lines = []
    if last_seen_rank:
        meta_lines.append(f'<span class="label">最后在榜:</span> #{last_seen_rank} ({last_seen_date})')
    if dropped_date:
        meta_lines.append(f'<span class="label">掉出日期:</span> {dropped_date}')
    if status == 'dead' and dead_confirmed_date:
        meta_lines.append(f'<span class="label">变狗确认:</span> {dead_confirmed_date}')
    if status == 'tracking' and track_expiry_date:
        meta_lines.append(f'<span class="label">跟踪截止:</span> {track_expiry_date}')
    if first_seen_date:
        meta_lines.append(f'<span class="label">首次入榜:</span> {first_seen_date}')

    meta_html = '<div class="meta-row">' + '<br>'.join(meta_lines) + '</div>' if meta_lines else ''

    return f'''  <div class="product-card {card_class}" data-type="{' '.join(card_types)}">
    <div class="rank-badge">#{last_seen_rank or '-'}</div>
    {badge}
    {img_html}
    <a class="product-title" href="{product_url}" target="_blank">{title}</a>
    <div class="meta-row"><span class="label">ASIN:</span> {asin}</div>
    {meta_html}
  </div>'''


def main():
    parser = argparse.ArgumentParser(description='生成Amazon BSR HTML看板（双标签页）')
    parser.add_argument('--data', required=True, help='当天BSR CSV文件路径')
    parser.add_argument('--diff', help='对比结果JSON文件路径（可选）')
    parser.add_argument('--tracking', help='变狗跟踪表CSV文件路径（可选）')
    parser.add_argument('--output', required=True, help='输出HTML文件路径')
    parser.add_argument('--category', default='未知类目', help='类目名称')
    parser.add_argument('--threshold', type=int, default=10, help='变动阈值')
    parser.add_argument('--track-days', type=int, default=7, help='变狗跟踪期限天数')
    parser.add_argument('--site', default='US', help='站点代码: US/UK/DE/FR/IT/ES/JP/CA/AU/IN/MX/BR (默认US)')
    args = parser.parse_args()

    # 站点信息
    site_code = args.site.upper()
    _, currency_code, currency_symbol, site_name = get_site_info(site_code)
    currency_display = f"{currency_code} ({currency_symbol})"

    today_data = load_csv(args.data)
    diff_data = load_json(args.diff)
    tracking_data = load_tracking(args.tracking)

    # ===== BSR标签页数据 =====
    bsr_items = []
    if diff_data and 'all_today' in diff_data:
        bsr_items = diff_data['all_today']
        if 'dropped' in diff_data:
            bsr_items.extend(diff_data['dropped'])
    else:
        bsr_items = today_data
        for item in bsr_items:
            item['change_type'] = 'unchanged'
            item['prev_rank'] = None
            item['rank_change'] = None

    def bsr_sort_key(item):
        rank = item.get('rank')
        if rank is None or rank == '':
            return (1, 999)
        try:
            return (0, int(rank))
        except (ValueError, TypeError):
            return (1, 999)
    bsr_items.sort(key=bsr_sort_key)
    bsr_cards_html = '\n'.join(render_bsr_card(item, site_code) for item in bsr_items)
    if not bsr_cards_html:
        bsr_cards_html = '<div class="no-data">暂无商品数据</div>'

    # BSR统计
    if diff_data:
        s = diff_data.get('summary', {})
        new_count = s.get('new_count', 0)
        dropped_count = s.get('dropped_count', 0)
        riser_count = s.get('riser_count', 0)
        faller_count = s.get('faller_count', 0)
        variation_count = s.get('variation_replacement_count', 0)
        total_count = s.get('today_count', len(today_data))
    else:
        new_count = dropped_count = riser_count = faller_count = variation_count = 0
        total_count = len(today_data)

    # ===== 变狗标签页数据 =====
    dead_items = [item for item in tracking_data if item.get('status') == 'dead']
    tracking_items = [item for item in tracking_data if item.get('status') == 'tracking']
    expired_items = [item for item in tracking_data if item.get('status') == 'expired']

    # 近7天变狗
    from datetime import datetime as dt
    today = dt.now().date()
    dead_recent = []
    for item in dead_items:
        dcd = item.get('dead_confirmed_date', '')
        if dcd:
            try:
                d = dt.strptime(dcd, '%Y-%m-%d').date()
                if (today - d).days <= 7:
                    dead_recent.append(item)
            except (ValueError, TypeError):
                pass

    dead_count = len(dead_items)
    tracking_count = len(tracking_items)
    expired_count = len(expired_items)
    dead_recent_count = len(dead_recent)

    # 变狗卡片：变狗在前，然后跟踪中，最后过期
    all_dead_items = dead_items + tracking_items + expired_items
    dead_cards_html = '\n'.join(render_dead_card(item, site_code) for item in all_dead_items)
    if not dead_cards_html:
        dead_cards_html = '<div class="no-data">暂无变狗跟踪数据（首次运行后次日开始积累）</div>'

    # 日期
    date_str = today_data[0].get('date', '') if today_data else datetime.now().strftime('%Y-%m-%d')
    gen_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    html = HTML_TEMPLATE.format(
        site_code=site_code,
        site_name=site_name,
        currency=currency_display,
        category=args.category,
        date=date_str,
        threshold=args.threshold,
        track_days=args.track_days,
        total_count=total_count,
        new_count=new_count,
        dropped_count=dropped_count,
        riser_count=riser_count,
        faller_count=faller_count,
        variation_count=variation_count,
        dead_count=dead_count,
        tracking_count=tracking_count,
        expired_count=expired_count,
        dead_recent_count=dead_recent_count,
        bsr_cards_html=bsr_cards_html,
        dead_cards_html=dead_cards_html,
        gen_time=gen_time,
    )

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"HTML看板已生成: {args.output}")
    print(f"  站点: {site_name}({site_code}) 货币: {currency_display}")
    print(f"  [BSR变动] 总数:{total_count} 新上榜:{new_count} 落榜:{dropped_count} 上升:{riser_count} 下降:{faller_count}")
    print(f"  [变狗商品] 累计变狗:{dead_count} 跟踪中:{tracking_count} 已过期:{expired_count} 近7天变狗:{dead_recent_count}")


if __name__ == '__main__':
    main()
