

# Amazon BSR Tracker

## 数据权限（优先于下文所有自动化流程）
默认仅生成本地文件，upload_html 默认为 false。以下上传、同步、发送、定时执行和覆盖操作均为可选功能，必须先取得用户对目标、范围和频率的明确授权。未授权时跳过相关步骤。默认分享范围为私有，不得自行扩大可见范围。公开链接及删除已有数据须分别确认。不要把真实配置提交到代码仓库。

## 概述

本技能用于自动化采集亚马逊指定类目的BSR前100名商品数据，进行日度变动对比，对掉出BSR的ASIN持续跟踪是否变狗，生成双标签页HTML看板，并每日自动发送简报。支持定时运行、飞书表格、公开看板链接。

## 初次配置流程（首次使用必须执行）

首次使用时，通过对话引导用户完成以下配置，保存为 `bsr_config.json`：

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `site` | 站点代码 | US |
| `main_category` | 大类目 | 必填 |
| `sub_category` | 小类目 | 必填 |
| `threshold` | 排名变动阈值（名） | 10 |
| `track_days` | 变狗跟踪期限（天） | 7 |
| `schedule_time` | 每日运行时间 | 10:00 |
| `table_type` | 表格产出方式 | `excel`（未对接飞书时）/ `feishu`（对接飞书时） |
| `report_format` | 简报形式 | `A`（极简文本）/ `B`（Markdown表格）/ `C`（卡片富文本） |
| `report_channel` | 简报发送渠道 | `dialog`（对话框）/ `feishu_bot`（飞书机器人） |
| `upload_html` | 是否上传HTML生成公开链接 | false |
| `data_dir` | 数据持久化目录（绝对路径） | 自动生成，见下文 |

> **关键设计**：所有数据（配置、BSR快照、变狗跟踪表、HTML看板、diff结果）都保存在固定的本地持久化目录中。定时任务在新会话中执行时，先读取该目录下的配置文件和历史数据，不依赖会话上下文。

**配置引导步骤：**

1. **选择站点（可切换，共21个站点）**：向用户展示所有支持的站点列表，按区域分组，让用户选择：
   ```
   请选择要追踪的亚马逊站点（共21个，均有BSR榜单）：

   【美洲】
   1. US  美国站   (amazon.com,     USD $)   ← 默认
   2. CA  加拿大站 (amazon.ca,      CAD $)
   3. MX  墨西哥站 (amazon.com.mx,  MXN $)
   4. BR  巴西站   (amazon.com.br,  BRL R$)

   【欧洲】
   5. UK  英国站   (amazon.co.uk,   GBP £)
   6. DE  德国站   (amazon.de,      EUR €)
   7. FR  法国站   (amazon.fr,      EUR €)
   8. IT  意大利站 (amazon.it,      EUR €)
   9. ES  西班牙站 (amazon.es,      EUR €)
   10. NL 荷兰站   (amazon.nl,      EUR €)
   11. SE 瑞典站   (amazon.se,      SEK kr)
   12. PL 波兰站   (amazon.pl,      PLN zł)
   13. BE 比利时站 (amazon.com.be,  EUR €)
   14. TR 土耳其站 (amazon.com.tr,  TRY ₺)

   【亚太/中东/非洲】
   15. JP 日本站   (amazon.co.jp,   JPY ¥)
   16. AU 澳洲站   (amazon.com.au,  AUD $)
   17. IN 印度站   (amazon.in,      INR ₹)
   18. SG 新加坡站 (amazon.sg,      SGD $)
   19. AE 阿联酋站 (amazon.ae,      AED د.إ)
   20. SA 沙特站   (amazon.sa,      SAR ﷼)
   21. ZA 南非站   (amazon.co.za,   ZAR R)

   请输入站点编号、代码或中文名（默认1/US）：
   ```
   - 用户输入编号、代码、中文名均可识别，如"6"、"DE"、"德国站"都能识别
   - 选择后确认站点域名、货币、语言
   - 主流站点（前12个）BSR数据丰富；其他站点部分类目可能数据较少，建议通过导航确认
   - 后续可随时说"切换到XX站"来更改（见"切换站点"章节）

2. 询问大类目和小类目（根据所选站点，类目标识符可能因语言不同，需通过导航确认）
3. 询问变动阈值（默认10）和跟踪期限（默认7天）
4. 询问每日运行时间（默认10:00，可调整）
5. 检测是否已对接飞书：
   - 已对接 → 询问表格用飞书还是Excel，简报用对话框还是飞书机器人
   - 未对接 → 默认Excel表格 + 对话框简报
6. 展示三种简报形式预览，让用户选择A/B/C
7. 询问是否上传HTML生成公开链接（默认不上传）
8. 确认所有配置，保存为 `bsr_config.json`，创建定时任务

**配置文件示例：**
```json
{
  "site": "US",
  "main_category": "Kitchen & Dining",
  "sub_category": "Water Bottles",
  "threshold": 10,
  "track_days": 7,
  "schedule_time": "10:00",
  "table_type": "excel",
  "report_format": "C",
  "report_channel": "dialog",
  "upload_html": false,
  "category_slug": "kitchen/water-bottles",
  "data_dir": "~/amazon_bsr_data/US_kitchen_water_bottles",
  "dashboard_file_token": "",
  "dashboard_public_url": "",
  "dashboard_folder_token": "",
  "feishu_table_token": "",
  "feishu_tracking_token": ""
}
```

> `data_dir` 在初次配置时自动生成，格式为 `{用户主目录}/amazon_bsr_data/{站点}_{大类目}_{小类目}/`。
> `dashboard_*` 和 `feishu_*_token` 在首次使用后自动填充，无需用户手动填写。

## 定时任务配置

初次配置完成后，自动创建每日定时任务：

- **默认时间**：每天 10:00（用户可在配置时调整）
- **使用工具**：`create_cron_job`（cron表达式 `0 10 * * *`）
- **任务标题**：`BSR追踪-{类目}-每日采集`
- **任务内容（query字段，必须包含数据目录路径）**：
  ```
  本次请求是由「BSR追踪-{类目}-每日采集」定时任务到时触发的。
  请执行亚马逊BSR每日追踪流程：
  1. 读取配置文件：{data_dir}/bsr_config.json
  2. 从该目录中查找前一天的BSR快照文件（bsr_*.csv）和变狗跟踪表（dead_tracking_*.csv）
  3. 执行完整流程：采集→对比→变狗检测→看板→简报
  4. 所有产出保存到 {data_dir}/ 目录
  5. 通过对话框发送每日简报
  ```
- **修改时间**：用户说"把运行时间改成X点"时，用 `update_cron_job` 更新
- **暂停/恢复**：用户说"暂停/恢复BSR追踪"时，用 `update_cron_job` 切换enable

**关键：新会话数据恢复机制**

定时任务触发时是一个全新的会话，没有之前的上下文。必须通过以下方式恢复数据：

1. **配置文件路径固定**：`bsr_config.json` 保存在 `data_dir` 中，query中明确给出绝对路径
2. **历史数据按日期命名**：BSR快照文件名为 `bsr_{站点}_{类目}_{YYYYMMDD}.csv`，新会话可按日期查找前一天文件
3. **变狗跟踪表单文件持续更新**：`dead_tracking_{站点}_{类目}.csv` 始终在同一位置，新会话直接读取
4. **飞书表格模式**：通过 `feishu_table_token` 和 `feishu_tracking_token` 直接读取飞书表格历史数据
5. **HTML看板覆盖更新**：通过 `dashboard_file_token` 覆盖上传，固定链接不变

**注意**：定时任务触发时，agent自动执行全部流程，无需用户干预。若遇验证码等需要人工操作的情况，在对话框中通知用户。

## 切换站点（后续可随时更改）

用户后续可随时切换追踪的站点，无需重新配置全部参数。

**触发方式**：
- "切换到英国站" / "换成德国站" / "改成日本站"
- "把站点改成UK" / "switch to DE"

**切换流程**：
1. 确认用户要切换到的目标站点（展示站点列表供确认）
2. 读取当前 `bsr_config.json`，保留其他配置（阈值、跟踪期限、运行时间、简报形式等）
3. 更新 `site` 字段为新站点代码
4. 更新 `data_dir` 为新站点对应的数据目录（`{用户主目录}/amazon_bsr_data/{新站点}_{类目}/`）
5. 重置站点相关token（`dashboard_file_token`、`dashboard_public_url`、`feishu_table_token`等，因为新站点需要重新创建）
6. 询问是否保持相同的类目，还是需要重新选择类目（不同站点类目标识符可能不同）
7. 保存更新后的配置到新的 `data_dir`
8. 更新定时任务的query，指向新的 `data_dir` 路径
9. 首次运行新站点时，因没有前一天数据，跳过对比，仅展示当天榜单

**注意事项**：
- 切换站点后，旧站点的数据保留在原目录中，不会删除
- 新站点首次运行无历史数据，对比和变狗跟踪从第二天开始
- 不同站点的类目标识符可能因语言不同，需通过导航确认
- 若用户希望同时追踪多个站点，需为每个站点创建独立的配置和定时任务

## 每日产出

每天运行后产出 **2个表格 + 1个HTML看板 + 1份简报**：

| 产物 | 产出方式 | 说明 |
|------|----------|------|
| BSR当日快照 | Excel(.xlsx) 或 飞书表格 | 当天BSR前100名完整数据 |
| 变狗跟踪总表 | Excel(.xlsx) 或 飞书表格 | 持续更新的ASIN生命周期跟踪表 |
| HTML看板 | 本地HTML文件 + 可选飞书云空间固定公开链接 | 双标签页：BSR变动 / 变狗商品；上传后获得永久固定链接，每日覆盖更新，对方刷新即最新 |
| 每日简报 | 对话框消息 或 飞书机器人消息 | 新上榜/落榜/上升/下降/变狗汇总 |

### 表格产出方式

**Excel模式（默认）：**
- BSR快照：`bsr_data/bsr_{站点}_{类目}_{YYYYMMDD}.xlsx`
- 跟踪表：`bsr_data/dead_tracking_{站点}_{类目}.xlsx`
- 使用 `sheet` skill 生成格式化Excel

**飞书表格模式（需对接飞书）：**
- BSR快照：每日新建或追加到飞书多维表格
- 跟踪表：持续更新同一个飞书表格
- 使用 `lark-base` 或 `sheet` skill 操作
- 首次运行时创建表格并记录table_token到配置文件

## 数据持久化目录结构（核心）

**所有数据必须保存在固定的本地目录中**，确保定时任务在新会话中也能读取历史数据。

**目录路径**：`{用户主目录}/amazon_bsr_data/{站点}_{大类目}_{小类目}/`

示例：`~/amazon_bsr_data/US_Kitchen_Water_Bottles/`

**目录内容**：
```
{data_dir}/
├── bsr_config.json                    # 配置文件（含所有参数和token）
├── bsr_{站点}_{类目}_20260914.csv     # 每日BSR快照（原始CSV，用于对比）
├── bsr_{站点}_{类目}_20260915.csv     # 每日BSR快照
├── ...
├── dead_tracking_{站点}_{类目}.csv    # 变狗跟踪总表（持续更新，单文件）
├── diff_20260915.json                 # 每日对比结果
├── dead_check_results_20260915.csv    # 每日变狗检测结果
├── bsr_dashboard_{站点}_20260915.html  # 每日HTML看板
├── bsr_{站点}_{类目}_20260915.xlsx     # 每日BSR快照Excel（可选）
├── dead_tracking_{站点}_{类目}.xlsx    # 变狗跟踪表Excel（可选）
└── report_20260915.txt                # 每日简报文本
```

**持久化规则**：
1. `bsr_config.json` 始终在 `data_dir` 根目录，定时任务query中给出绝对路径
2. BSR快照按日期命名，保留历史所有日期（用于回溯对比）
3. 变狗跟踪表是**单文件持续更新**，不按日期拆分
4. diff结果和检测结果按日期命名，可用于排查问题
5. HTML看板按日期命名，最新版同时覆盖上传到飞书云空间（固定链接）
6. 新会话启动时，先读 `bsr_config.json` 获取 `data_dir`，再按日期查找前一天快照

## 工作流程

### 第一步：读取配置和历史数据（新会话关键步骤）

1. **读取配置文件**：从 `{data_dir}/bsr_config.json` 读取所有配置参数
   - 若配置文件不存在 → 进入"初次配置流程"
   - 定时任务触发时，从query中获取 `data_dir` 绝对路径
2. **查找前一天BSR快照**：在 `data_dir` 中按日期命名规则查找前一天的CSV文件
   - 文件名格式：`bsr_{站点}_{类目}_{YYYYMMDD}.csv`
   - 找到则用于对比，找不到则跳过对比（首次运行或断档）
3. **读取变狗跟踪表**：`dead_tracking_{站点}_{类目}.csv`（单文件，持续更新）
   - 若不存在则创建空表
4. **确认所有路径**：基于 `data_dir` 构建当天所有产出文件的路径

### 第二步：确认站点并构建BSR页面URL

从 `references/category_paths.md` 的站点映射表中获取对应域名和货币。

BSR页面URL格式：
```
https://www.{站点域名}/gp/bestsellers/{类目标识符}
```

- 第1页：`.../bestsellers/{类目标识符}`（初始显示#1-#30，滚动到底部后JS追加加载#31-#50）
- 第2页：`.../bestsellers/{类目标识符}?pg=2`（初始显示#51-#80，滚动到底部后JS追加加载#81-#100）

**重要页面结构说明（2025年后亚马逊改版）：**
- BSR页面已改为**每页初始渲染30条**，剩余20条通过滚动到底部触发JS动态加载
- 第1页完整50条 = 初始#1-30 + 滚动追加#31-50
- 第2页完整50条 = 初始#51-80 + 滚动追加#81-100
- 若不滚动或滚动后未等待JS加载，每页只能拿到30条，两页合计仅60条
- **必须滚动到底部并等待JS追加加载完成，才能拿到每页完整50条**

非美国站类目标识符可能因语言不同，若URL 404则通过导航进入。

### 第三步：浏览器采集BSR数据（100条强制保障）

**默认使用浏览器自动化采集，不使用Python爬虫。**

**铁律：最终汇报时必须有100条结果。少于100条必须重新执行采集，不得交付不完整数据。**

#### 3.1 无登录测试

先在未登录状态下打开BSR第1页，检查是否出现验证码或登录墙。正常显示则继续，受阻则请求用户登录。

#### 3.2 采集字段

rank, asin, title, price, rating, review_count, image_url, **parent_asin**（父体ASIN，用于识别变体替换）

**parent_asin采集方法**：
- BSR列表页通常不直接显示父体ASIN
- 在缺失字段补采环节，对新上榜和落榜的ASIN访问详情页时，顺便提取父体ASIN
- 父体ASIN可从变体选择器的data属性、`#variation_color_name`等元素、或页面JSON数据中提取
- 若商品无变体（独立ASIN），parent_asin留空即可
- 有了parent_asin后，对比脚本可自动识别"同一父体下子体A掉榜、子体B新上榜"的变体替换情况

#### 3.3 懒加载与JS追加加载解决方案（核心）

亚马逊BSR页面采用**两段式加载**：页面初始渲染30条商品，滚动到底部后通过JS动态追加剩余20条。同时商品图片使用懒加载。必须同时解决这两个问题才能拿到完整50条/页。

**策略1：触发JS追加加载（最关键，必须先做）**

每页打开后，必须滚动到底部触发JS追加加载#31-50（或#81-100）：

1. 页面加载完成后等待2秒
2. 缓慢滚动到底部（分3-4次，每次间隔1秒）
3. 到达底部后**等待5秒**（JS追加加载需要时间，这是最关键的等待）
4. 观察页面底部是否出现新的商品卡片（排名#31+或#81+）
5. 若5秒后未出现新卡片，向上滚动约500px再滚回底部，再次等待3秒
6. 重复步骤4-5最多2次，确保JS追加加载触发

**判断JS追加加载是否完成的标准：**
- 页面中出现排名#31-#50（第1页）或#81-#100（第2页）的商品卡片
- 页面底部不再有"加载更多"的提示或旋转加载图标
- 页面总高度不再增加

**策略2：渐进式深度滚动（追加加载完成后执行）**

JS追加加载完成后，执行深度滚动触发图片懒加载：
1. 从顶部开始，每次滚动约600px，每次滚动后等待1秒
2. 滚动到底部后，等待2秒
3. 从底部缓慢滚回顶部（每次600px，间隔0.5秒）
4. 再次滚动到底部，等待2秒
5. 整个过程重复 **2轮**

**策略3：JS强制触发图片懒加载（滚动后执行）**
```javascript
// 强制触发所有图片懒加载
document.querySelectorAll('img[data-src], img.lazy, img[data-a-dynamic-image]').forEach(img => {
  if (img.dataset.src) img.src = img.dataset.src;
  if (img.dataset.aDynamicImage) {
    try { const urls = JSON.parse(img.dataset.aDynamicImage); const keys = Object.keys(urls); if(keys.length) img.src = urls[keys[keys.length-1]]; } catch(e){}
  }
});
// 滚动到每个商品卡片位置触发渲染
document.querySelectorAll('[id^="p13n-asin-index"], .zg-grid-general-faceout, .zg-item-immersion, [data-component-type="s-search-result"]').forEach((el, i) => {
  setTimeout(() => el.scrollIntoView({behavior:'smooth', block:'center'}), i * 150);
});
```

**策略4：逐个卡片hover触发（对仍缺失的卡片）**
对提取后发现字段不完整的商品卡片，用鼠标移动到卡片上方hover 1秒，触发卡片内动态内容加载。

**策略5：页面缩放触发重排（兜底）**
若以上策略后仍有卡片未渲染或JS追加加载未触发，调整浏览器窗口大小（最大化→还原→最大化），触发页面重排和重新加载。

#### 3.4 单页采集流程（每页执行，含数量检查）

对BSR第1页和第2页分别执行：

1. **打开页面**：输入URL，等待页面初始加载完成（标题栏不再转圈），再等待2秒
2. **触发JS追加加载（策略1）**：缓慢滚动到底部，到达底部后等待5秒，确认#31-50（或#81-100）的卡片已出现
   - 若5秒后未出现追加内容，向上滚动500px再滚回底部，再等3秒（最多重试2次）
   - 仍未出现则执行策略5（缩放重排）后再次滚动
3. **执行策略2**（2轮渐进式深度滚动，触发图片懒加载）
4. **执行策略3**（JS强制触发图片懒加载），执行后等待2秒
5. **第一轮提取**：遍历当前页面所有商品卡片，提取7个字段，记录已提取的ASIN集合和数量
6. **本页数量检查**：
   - 每页目标50条（初始30条+JS追加20条）
   - 若提取到 **30-40条** → 说明JS追加加载未完全触发，回到步骤2重新滚动触发（最多2次）
   - 若提取到 **< 30条** → 页面加载异常，刷新页面从步骤1重新开始（本页最多重试2次）
   - 若提取到 **≥ 45条** → 继续下一步
7. **二次滚动+等待**：从底部滚回顶部再滚到底部，等待2秒
8. **第二轮提取**：再次遍历所有商品卡片，将第一轮缺失的字段补全，将新发现的商品卡片加入
9. **对字段不完整的卡片执行策略4**（逐个hover触发），等待1秒后补采该卡片字段
10. **合并去重**：两轮结果按ASIN合并，同一ASIN取字段更完整的那条
11. **本页最终数量确认**：记录本页实际提取数量，应接近50条

#### 3.5 合并后100条强制校验（关键关卡）

两页都采集完成后，合并数据并执行以下检查：

**检查1：总数必须=100**
- 合并后总数 < 100 → **整个采集流程重新执行**（从打开第1页开始）
- 重新执行时，重点加强策略1（JS追加加载触发）：底部等待时间增加到8秒，滚动重试次数增加到3次
- 若总数恰好=60 → 说明两页都只拿到了初始30条，JS追加加载完全未触发，必须重点检查滚动触发
- 若总数在61-90之间 → 说明部分页面的JS追加加载未完全触发，针对性加强该页的滚动
- 完整流程最多重试 **3次**
- 3次后仍不足100 → 暂停并报告："采集3次后仍不足100条（实际X条），可能是页面结构变化或反爬限制，请检查浏览器状态后手动触发重试"

**检查2：排名连续性（1-100无断号）**
- 检查rank字段是否覆盖1-100所有整数
- 若有断号（如缺少#37、#82），定位缺失排名：
  - 回到对应页面（#1-50在第1页，#51-100在第2页）
  - 滚动到缺失排名附近的位置，执行策略2+策略3
  - 重新提取该区域的商品卡片
  - 补采后再次检查连续性
- 断号补采最多重试2次，仍缺失则记录该排名为"未采集到"

**检查3：ASIN唯一性**
- 100条记录中ASIN不得重复
- 若有重复，去重后数量不足100则按检查1处理

#### 3.6 缺失字段补采（价格/评分/评论数）

100条数量达标后，检查每条记录的字段完整性。对**缺失 price、rating、review_count 中任一字段**的ASIN，执行单独补采：

1. 收集所有字段不完整的ASIN列表
2. 逐个打开商品详情页 `https://www.{站点域名}/dp/{ASIN}`
3. 从详情页提取缺失字段：
   - **price**：详情页价格区域（`.a-price .a-offscreen` 或购买按钮旁价格）
   - **rating**：商品标题下方的星级评分（`#acrPopover` 的 title 属性）
   - **review_count**：评分旁的评论数（`#acrCustomerReviewText`）
4. 每个ASIN间隔 **2秒**，避免触发反爬
5. 补采后将字段写回对应记录
6. 部分商品本身可能确实没有评分（新品零评论）或价格（不可售），补采后仍为空则标记为 `N/A`，不算采集失败

#### 3.7 采集结果最终校验

补采完成后，运行校验脚本做最终确认：
```bash
python scripts/validate_data.py --data {data_dir}/bsr_{站点}_{类目}_{YYYYMMDD}.csv --require-100
```

`--require-100` 参数开启严格模式：
- **总记录数必须=100**，否则校验失败
- ASIN完整率必须100%
- 标题完整率≥98%
- 价格完整率≥90%（部分不可售商品可能无价格）
- 评分完整率≥85%（新品可能无评分）
- 评论数完整率≥85%
- 排名1-100必须连续无断号

**校验不通过时：**
- 总数≠100 → 回到3.5重新执行整个采集流程
- 字段缺失率高 → 增加补采轮次
- 最终仍不达标 → 不得进入下一步，必须报告问题

#### 3.8 反爬注意事项

- 两页之间间隔 **3-5秒**
- 补采详情页每个间隔 **2秒**
- 使用有界面浏览器，**禁止headless模式**
- 若中途出现验证码，暂停并请求用户手动完成验证后继续
- 单日同一类目完整采集不要超过3次（重试不计入）
- 重试时适当延长等待时间，避免频繁刷新触发反爬

### 第四步：保存BSR当日快照表

将采集到的100条数据保存为CSV到 `{data_dir}/` 目录：
- 文件名：`bsr_{站点}_{类目}_{YYYYMMDD}.csv`
- CSV列顺序：`rank, asin, title, price, rating, review_count, image_url, category, date, site`

**Excel模式：** 使用 `sheet` skill 将CSV转为格式化Excel，保存到 `{data_dir}/`。
**飞书模式：** 使用 `lark-base` skill 写入飞书多维表格，首次创建时记录 `feishu_table_token` 到配置文件。

### 第五步：更新变狗跟踪总表

```bash
python scripts/update_tracking.py \
  --today {data_dir}/bsr_{站点}_{类目}_{YYYYMMDD}.csv \
  --tracking {data_dir}/dead_tracking_{站点}_{类目}.csv \
  --date {YYYY-MM-DD} --track-days {跟踪期限} --site {站点} \
  --output {data_dir}/dead_tracking_{站点}_{类目}.csv
```

状态流转：active（在榜）→ tracking（掉出跟踪）→ dead（变狗）/ expired（超期未变狗）
跟踪超期自动停止，避免待检查列表无限增长。

输出待检查变狗的ASIN列表到 `{data_dir}/to_check_{YYYYMMDD}.csv`。

### 第六步：变狗检测（浏览器批量检查）

逐个访问 `https://www.{站点域名}/dp/{ASIN}`，判断标准：
- 显示狗图片+"Sorry! We couldn't find that page"
- 标题含"Page Not Found"或"Sorry"
- 商品标题区域为空
- "Currently unavailable"且无购买按钮
- 重定向到首页或搜索页

每个间隔2-3秒，>20个分批休息。检测结果保存到 `{data_dir}/dead_check_results_{YYYYMMDD}.csv`，然后写回跟踪表。

### 第七步：对比前一天BSR数据

1. 在 `{data_dir}/` 中查找前一天的BSR快照文件（按日期命名）
2. 若存在，运行对比脚本：
```bash
python scripts/compare_bsr.py \
  --today {data_dir}/bsr_{站点}_{类目}_{YYYYMMDD}.csv \
  --yesterday {data_dir}/bsr_{站点}_{类目}_{前一天YYYYMMDD}.csv \
  --threshold {阈值} \
  --output {data_dir}/diff_{YYYYMMDD}.json
```
3. 输出：new_entries, dropped, risers, fallers, summary
4. 若前一天数据不存在，跳过对比，仅展示当天榜单

### 第八步：生成HTML看板（可选上传）

```bash
python scripts/generate_dashboard.py \
  --data {data_dir}/bsr_{站点}_{类目}_{YYYYMMDD}.csv \
  --diff {data_dir}/diff_{YYYYMMDD}.json \
  --tracking {data_dir}/dead_tracking_{站点}_{类目}.csv \
  --output {data_dir}/bsr_dashboard_{站点}_{YYYYMMDD}.html \
  --category "{大类目} > {小类目}" --threshold {阈值} \
  --track-days {跟踪期限} --site {站点}
```

**看板结构：**
- 头部：站点、类目、日期、货币、阈值、跟踪期限
- 标签页1：BSR榜单变动（5个子筛选）
- 标签页2：变狗商品（4个子筛选，变狗卡片红色边框+灰度）

**HTML上传与固定分享链接（可选，配置中upload_html=true时执行）：**

采用**飞书云空间固定文件 + 覆盖上传**方案，实现一个永久链接、内容自动同步更新。

**首次上传（配置时或首次运行时执行）：**
1. 在飞书云空间创建专用文件夹（如"BSR看板"），记录folder_token
2. 使用 `lark-cli drive +upload` 将HTML上传到该文件夹，文件名固定为 `bsr_dashboard_{站点}_{类目}.html`
3. 获取返回的 file_token，保存到 `bsr_config.json` 的 `dashboard_file_token` 字段
4. 设置文件公开权限：使用 `drive +permission-get-setting` 查看，只有在用户明确同意公开该文件后才可设为互联网可读
5. 拼接固定公开URL，保存到 `bsr_config.json` 的 `dashboard_public_url` 字段
6. 将固定URL显示在看板顶部和每日简报中

**后续每日更新（覆盖上传，链接不变）：**
1. 生成最新HTML后，使用 `lark-cli drive +upload` 的**覆盖上传模式**，用新HTML替换同一个文件（指定已有的file_token）
2. file_token和公开URL**保持不变**
3. 对方收藏固定链接后，每次刷新浏览器即可看到最新数据，无需重新发送链接

**未对接飞书时的降级方案：**
- 使用 `FileBatchUpload` 上传HTML获取临时公开URL
- 每次运行生成新URL，简报中附带当日链接
- 建议对接飞书以获得固定链接体验

**配置文件新增字段：**
```json
{
  "dashboard_file_token": "filecnxxxxxxxx",
  "dashboard_public_url": "https://xxx.feishu.cn/file/xxxxxx",
  "dashboard_folder_token": "fldcnxxxxxxxx"
}
```

### 第九步：生成并发送每日简报

```bash
python scripts/generate_report.py \
  --diff {data_dir}/diff_{YYYYMMDD}.json \
  --tracking {data_dir}/dead_tracking_{站点}_{类目}.csv \
  --format {A/B/C} --site {站点} --category {类目} \
  --date {YYYY-MM-DD} --dashboard-url {dashboard_public_url} \
  --output {data_dir}/report_{YYYYMMDD}.txt
```

**三种简报形式（初次配置时用户选择）：**

- **形式A：极简文本版** — 一行一类，适合快速浏览
- **形式B：Markdown表格版** — 结构化表格，信息完整
- **形式C：卡片富文本版** — emoji图标+分隔线，适合飞书机器人推送

**发送渠道：**
- `dialog`：在agent对话框中直接发送简报内容
- `feishu_bot`：通过飞书机器人发送到指定群（需配置webhook）

### 第十步：交付

1. 展示BSR快照表路径/链接
2. 展示变狗跟踪表路径/链接
3. 展示HTML看板（本地路径或公开链接）
4. 发送每日简报
5. 简要汇报：采集数量、变动汇总、新变狗ASIN

## 每日简报三种形式

### 形式A：极简文本版
```
📊 BSR日报 | 2026-09-11 | 水杯类目(US)
🆕 新上榜(3): #23 Insulated Bottle | #45 Collapsible Travel | #67 Glass Bottle
📉 落榜(2): 昨#15 Old Brand Sport | 昨#38 Discontinued Tumbler
📈 上升(4): Stanley ↑17→#8 | Owala ↑16→#12 | HydroFlask ↑13→#31 | SimpleModern ↑13→#55
📉 下降(3): Takeya ↓20→#42 | Contigo ↓18→#71 | CamelBak ↓14→#88
💀 变狗(2): B00DEAD001(昨#33) | B00DEAD002(昨#61)
👉 看板: [链接]
```

### 形式B：Markdown表格版
含完整表格：新上榜（排名/ASIN/标题/价格/评分/评论数）、落榜、上升、下降、变狗。

### 形式C：卡片富文本版
emoji图标+分隔线+价格评分行，适合飞书机器人推送。

> 具体三种形式的完整预览见初次配置引导时展示。

## 常用命令汇总

| 需求 | 触发方式 |
|------|----------|
| 初次配置 | "帮我配置BSR追踪" |
| 手动运行 | "现在跑一次BSR追踪" / "重新采集今天的数据" |
| **切换站点** | "切换到英国站" / "换成德国站" / "把站点改成JP" |
| 修改运行时间 | "把运行时间改成下午3点" |
| 暂停/恢复 | "暂停BSR追踪" / "恢复BSR追踪" |
| 修改阈值 | "把变动阈值改成20名" |
| 修改跟踪期限 | "把变狗跟踪期限改成14天" |
| 切换简报形式 | "把简报改成表格形式" / "换成卡片形式" |
| 开启/关闭看板分享 | "把HTML看板上传生成公开链接" / "不要上传了" |
| 查看当前配置 | "查看当前BSR追踪配置" |

## 关键注意事项

### 反爬与稳定性
- 必须使用有界面浏览器，禁止headless
- BSR采集页面间间隔3-5秒，变狗检测每个间隔2-3秒
- 遇验证码暂停并请求用户手动完成
- **100条铁律**：最终汇报必须有100条，少于100条自动重新执行采集（最多3次完整重试），3次后仍不足则报告并请求人工介入
- **页面结构注意**：亚马逊BSR已改为每页初始30条+滚动JS追加20条，必须滚动到底部等待5秒以上触发追加加载，否则只能拿到60条
- 重试时重点加强JS追加加载触发（底部等待时间、滚动重试次数）

### 变狗检测准确性
- "Currently unavailable"需结合无购买按钮+标题缺失判断
- 首次变狗建议次日复检，note标记"待确认"
- 页面加载不完全时等待3秒再判断

### 数据质量
- ASIN必须10位字母数字精确提取，加载时自动标准化（去空格、统一大写）
- 价格保留原始货币符号，不做汇率转换
- 变狗跟踪表title/image_url以首次采集为准
- **变体现象说明**：同一品牌的不同尺寸/颜色/规格是独立ASIN，各自有独立BSR排名。当A尺寸掉榜、B尺寸上榜时，会同时出现在"落榜"和"新上榜"中，标题图片高度相似但ASIN不同。看板中每张卡片均显示ASIN，可据此区分。这是正常现象，不是数据错误。
- **变体替换识别**：若新上榜和落榜的ASIN具有相同的parent_asin（父体ASIN），则判定为"父体内部变体替换"，而非真正的新品上榜/竞品落榜。看板中用紫色`↔ VAR`（新上榜）和橙色`↔ REPL`（落榜）标签区分，并提供"变体替换"子筛选标签。
- 对比脚本会检测重复ASIN和ASIN格式不一致，发现异常时输出警告

### 定时任务与数据持久化
- 定时任务触发时是**全新会话**，没有之前的上下文，必须从 `{data_dir}/bsr_config.json` 读取配置和历史数据
- 定时任务的query中**必须包含data_dir绝对路径**，否则新会话无法找到数据
- 所有数据文件保存在固定 `data_dir`，不依赖会话临时目录
- BSR快照按日期命名保留历史，变狗跟踪表单文件持续更新
- 遇需人工操作的情况（验证码/登录）在对话框通知用户
- 修改运行时间用 `update_cron_job`，暂停/恢复切换enable

### 飞书对接
- 未对接飞书时默认Excel+对话框简报
- 对接飞书后可选择飞书表格+飞书机器人简报
- 飞书表格首次创建后记录 `feishu_table_token` / `feishu_tracking_token`，后续持续更新
- HTML看板上传后记录 `dashboard_file_token` / `dashboard_public_url`，后续覆盖上传保持固定链接

## 文件结构

```
amazon-bsr-tracker/
├── SKILL.md                          # 本文件
├── scripts/
│   ├── compare_bsr.py                # BSR两日数据对比脚本
│   ├── update_tracking.py            # 变狗跟踪表维护脚本
│   ├── validate_data.py              # 采集数据完整性校验脚本
│   ├── generate_report.py            # 每日简报生成脚本（三种形式）
│   └── generate_dashboard.py         # HTML看板生成脚本（双标签页）
└── references/
    └── category_paths.md             # 亚马逊类目路径与站点映射表
```
