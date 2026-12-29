# Amazon Best Sellers Rank tracker

**[V · Verp Skills](https://github.com/Verp-1222/v-amazon-bsr-tracker)**  
Created by Verp · *Turn Experience into Intelligence.*

[中文](README.md) · [English](README.en.md)

Amazon Best Sellers Rank tracker — Validate market, category, threshold and daily snapshot; join by ASIN to classify gains, losses, entrants and exits and verify missing pages separately; deliver CSV, digest and HTML dashboard without inferring trends from one day

## Audience

For category analysts. A poor fit if you cannot provide the inputs for step one.

## Problem and deliverables

join by ASIN to classify gains, losses, entrants and exits and verify missing pages separately → deliver CSV, digest and HTML dashboard without inferring trends from one day

## Preview

![Browser capture](preview.png)

Browser capture · Fictional scenario. Original preview in Chinese.

## Installation

Download and extract the repository ZIP. Copy the entire [en/amazon-bsr-tracker-en](./en/amazon-bsr-tracker-en/SKILL.md) folder to ~/.agents/skills/ and restart Codex.

Requires a SKILL.md-compatible agent.  Live research requires authorized browser access. Feishu and scheduling need separate integrations and consent. Python 3 · `python scripts/generate_dashboard.py --data examples/demo.csv --output examples/local.html`

## Try it

> $amazon-bsr-tracker-en Demonstrate the relevant step offline with this fictional input. One daily snapshot with five ranked items

Expected takeaway · Five items with no prior trend evidence

## Workflow

1. Validate market, category, threshold and daily snapshot
2. join by ASIN to classify gains, losses, entrants and exits and verify missing pages separately
3. deliver CSV, digest and HTML dashboard without inferring trends from one day

## Files

`example.md` · `examples/` · `LICENSE.md` · `references/` · `scripts/` · `SKILL.md` · `workflow.md`

## Limitations

Use authorized inputs only. Verify outputs and keep credentials and personal data private.

## Author and license

[Verp](https://github.com/Verp-1222) · [LICENSE](LICENSE.md) · Free personal use. Team deployment and redistribution require permission.
