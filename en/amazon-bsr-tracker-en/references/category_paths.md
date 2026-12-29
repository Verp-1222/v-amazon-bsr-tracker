# 亚马逊类目路径与站点映射表

## 站点映射表（站点配置必查）

开始采集前必须确认目标站点，不同站点域名、货币、语言不同。

### 主流站点（BSR数据丰富，推荐使用）

| 站点代码 | 站点名称 | 域名 | 货币 | 货币符号 | 语言 | BSR URL前缀 |
|----------|----------|------|------|----------|------|-------------|
| US | 美国站 | amazon.com | USD | $ | en | `https://www.amazon.com/gp/bestsellers/` |
| UK | 英国站 | amazon.co.uk | GBP | £ | en | `https://www.amazon.co.uk/gp/bestsellers/` |
| DE | 德国站 | amazon.de | EUR | € | de | `https://www.amazon.de/gp/bestsellers/` |
| FR | 法国站 | amazon.fr | EUR | € | fr | `https://www.amazon.fr/gp/bestsellers/` |
| IT | 意大利站 | amazon.it | EUR | € | it | `https://www.amazon.it/gp/bestsellers/` |
| ES | 西班牙站 | amazon.es | EUR | € | es | `https://www.amazon.es/gp/bestsellers/` |
| JP | 日本站 | amazon.co.jp | JPY | ¥ | ja | `https://www.amazon.co.jp/gp/bestsellers/` |
| CA | 加拿大站 | amazon.ca | CAD | $ | en/fr | `https://www.amazon.ca/gp/bestsellers/` |
| AU | 澳大利亚站 | amazon.com.au | AUD | $ | en | `https://www.amazon.com.au/gp/bestsellers/` |
| IN | 印度站 | amazon.in | INR | ₹ | en/hi | `https://www.amazon.in/gp/bestsellers/` |
| MX | 墨西哥站 | amazon.com.mx | MXN | $ | es | `https://www.amazon.com.mx/gp/bestsellers/` |
| BR | 巴西站 | amazon.com.br | BRL | R$ | pt | `https://www.amazon.com.br/gp/bestsellers/` |

### 欧洲其他站点

| 站点代码 | 站点名称 | 域名 | 货币 | 货币符号 | 语言 | BSR URL前缀 |
|----------|----------|------|------|----------|------|-------------|
| NL | 荷兰站 | amazon.nl | EUR | € | nl | `https://www.amazon.nl/gp/bestsellers/` |
| SE | 瑞典站 | amazon.se | SEK | kr | sv | `https://www.amazon.se/gp/bestsellers/` |
| PL | 波兰站 | amazon.pl | PLN | zł | pl | `https://www.amazon.pl/gp/bestsellers/` |
| BE | 比利时站 | amazon.com.be | EUR | € | nl/fr | `https://www.amazon.com.be/gp/bestsellers/` |
| TR | 土耳其站 | amazon.com.tr | TRY | ₺ | tr | `https://www.amazon.com.tr/gp/bestsellers/` |

### 亚太/中东/非洲站点

| 站点代码 | 站点名称 | 域名 | 货币 | 货币符号 | 语言 | BSR URL前缀 |
|----------|----------|------|------|----------|------|-------------|
| SG | 新加坡站 | amazon.sg | SGD | $ | en | `https://www.amazon.sg/gp/bestsellers/` |
| AE | 阿联酋站 | amazon.ae | AED | د.إ | ar/en | `https://www.amazon.ae/gp/bestsellers/` |
| SA | 沙特站 | amazon.sa | SAR | ﷼ | ar | `https://www.amazon.sa/gp/bestsellers/` |
| EG | 埃及站 | amazon.eg | EGP | £ | ar/en | `https://www.amazon.eg/gp/bestsellers/` |
| ZA | 南非站 | amazon.co.za | ZAR | R | en | `https://www.amazon.co.za/gp/bestsellers/` |

**默认站点**：US（美国站）

> **说明**：以上21个站点均有BSR榜单。主流站点（前12个）BSR数据丰富、类目完整；其他站点部分类目可能数据较少，建议通过导航确认类目是否存在。所有站点的BSR页面URL格式一致：`/gp/bestsellers/{类目标识符}`。

### 站点相关URL格式

- BSR第1页：`{BSR URL前缀}{类目标识符}`
- BSR第2页：`{BSR URL前缀}{类目标识符}?pg=2`
- 商品详情页：`https://www.{域名}/dp/{ASIN}`
- 变狗检测访问：`https://www.{域名}/dp/{ASIN}`

### 价格与货币注意事项

- 采集时价格字段保留页面原始字符串（含当地货币符号），如 `$29.99`、`£24.99`、`€27.99`、`¥2980`
- 日本站价格通常无小数，如 `¥2,980`
- 欧洲站价格可能含增值税，显示方式与美国站不同
- 看板中价格直接显示采集到的原始字符串，无需转换

## 大类目标识符（以美国站为准）

| 大类目 | 标识符 | BSR路径 |
|--------|--------|---------|
| Kitchen & Dining (厨房餐饮) | `kitchen` | `/gp/bestsellers/kitchen` |
| Electronics (电子产品) | `electronics` | `/gp/bestsellers/electronics` |
| Sports & Outdoors (运动户外) | `sporting-goods` | `/gp/bestsellers/sporting-goods` |
| Beauty & Personal Care (美妆个护) | `beauty` | `/gp/bestsellers/beauty` |
| Home & Kitchen (家居厨房) | `home-garden` | `/gp/bestsellers/home-garden` |
| Toys & Games (玩具游戏) | `toys-and-games` | `/gp/bestsellers/toys-and-games` |
| Baby Products (母婴) | `baby-products` | `/gp/bestsellers/baby-products` |
| Books (图书) | `books` | `/gp/bestsellers/books` |
| Clothing, Shoes & Jewelry (服饰鞋包) | `fashion` | `/gp/bestsellers/fashion` |
| Tools & Home Improvement (工具家装) | `tools` | `/gp/bestsellers/tools` |
| Pet Supplies (宠物用品) | `pet-supplies` | `/gp/bestsellers/pet-supplies` |
| Automotive (汽车用品) | `automotive` | `/gp/bestsellers/automotive` |
| Office Products (办公用品) | `office-products` | `/gp/bestsellers/office-products` |
| Patio, Lawn & Garden (庭院花园) | `lawn-garden` | `/gp/bestsellers/lawn-garden` |
| Industrial & Scientific (工业科研) | `industrial` | `/gp/bestsellers/industrial` |

**注意**：非美国站的类目标识符可能因语言不同而有差异，如德国站使用德语类目名。若直接URL 404，务必通过该站点的导航菜单进入对应类目后复制URL。

## 小类目导航方式

亚马逊BSR页面左侧有子类目导航栏。进入大类目BSR页面后，左侧会显示该大类下的所有小类目，点击即可进入对应小类目的BSR榜单。

例如进入 `kitchen` 后，左侧可见：
- Bakeware (烘焙用具)
- Bar Tools & Drinkware (酒吧工具和饮具)
- Coffee, Tea & Espresso (咖啡茶和浓缩咖啡)
- Cookware (锅具)
- Dining & Entertaining (餐饮和娱乐)
- Glassware & Drinkware (玻璃器皿和饮具)
- Home Brewing & Wine Making (家庭酿造和酿酒)
- Kitchen & Table Linens (厨房和餐桌布草)
- Kitchen Utensils & Gadgets (厨房用具和小工具)
- Small Appliances (小家电)
- Storage & Organization (收纳整理)
- Wine Accessories (酒具配件)

点击小类目后，URL会变为类似：
`https://www.amazon.com/gp/bestsellers/kitchen/289865` （数字为小类目节点ID）

## 使用说明

1. 开始配置时先确认站点（默认US），从站点映射表获取域名和BSR URL前缀
2. 若用户提供的大类目在表中，使用对应标识符构建URL
3. 进入大类目页面后，通过左侧导航点击进入小类目
4. 小类目URL中的数字节点ID可记录下来，后续直接使用
5. 若大类目不在表中，通过对应站点首页 → Best Sellers → 左侧导航找到目标类目
6. 采集到新类目路径后，补充到此文件
7. 非美国站务必通过导航确认类目标识符，不要直接套用美国站路径

## 无登录访问验证

**已验证（美国站）**：亚马逊BSR页面在未登录状态下可正常访问，商品列表、排名、价格、评分、评论数等数据完整可见。采集无需登录账号。其他站点应同样支持无登录访问，如遇验证码或登录墙则启动登录辅助流程。
