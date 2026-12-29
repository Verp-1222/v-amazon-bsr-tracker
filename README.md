# 亚马逊 BSR 排名追踪

**[V · Verp Skills](https://github.com/Verp-1222/v-amazon-bsr-tracker)**  
作者 Verp · *Turn Experience into Intelligence.*

[中文](README.md) · [English](README.en.md)

亚马逊 BSR 排名追踪 — 确认站点、类目与阈值，验证当日快照；按 ASIN 与前日比对，区分升降、新入和掉榜，掉榜另查详情页；输出 CSV、简报和 HTML 看板，单日不推断趋势

## 适用场景

适合类目分析人员。不适合希望跳过「确认站点、类目与阈值，验证当日快照」直接拿到可靠结论的人。

## 解决的问题与输出

按 ASIN 与前日比对，区分升降、新入和掉榜，掉榜另查详情页 → 输出 CSV、简报和 HTML 看板，单日不推断趋势

## 示例效果

![页面截图](preview.png)

页面截图 · 模拟场景，原图为中文。

## 安装

下载并解压仓库 ZIP，将完整的 [zh/amazon-bsr-tracker-zh](./zh/amazon-bsr-tracker-zh/SKILL.md) 文件夹复制到个人技能目录 ~/.agents/skills/，重启 Codex。

需要支持 SKILL.md 的助手。 实时调研需要浏览器及站点访问权限。 飞书与定时功能需要额外连接和授权。 Python 3 · `python scripts/generate_dashboard.py --data examples/demo.csv --output examples/local.html`

## 使用示例

> $amazon-bsr-tracker-zh 用以下模拟信息演示相关环节，不联网。仅有一天的 5 个商品排名

预期要点 · 5 个商品，无前日趋势证据

## 工作流程

1. 确认站点、类目与阈值，验证当日快照
2. 按 ASIN 与前日比对，区分升降、新入和掉榜，掉榜另查详情页
3. 输出 CSV、简报和 HTML 看板，单日不推断趋势

## 目录

`example.md` · `examples/` · `LICENSE.md` · `references/` · `scripts/` · `SKILL.md` · `workflow.md`

## 注意事项

仅使用有权处理的材料。示例已模拟，真实输出须人工复核，勿上传凭证或个人资料。

## 作者与许可

[Verp](https://github.com/Verp-1222) · [LICENSE](LICENSE.md) · 个人自用免费，团队部署与再分发须另获许可。
