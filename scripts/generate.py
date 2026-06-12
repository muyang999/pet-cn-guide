"""
AI Content Generator - 用 DeepSeek API 批量生成狗用品评测文章
用法: python scripts/generate.py "best dog bed for large dogs" --category beds
"""
import os
import sys
import json
import argparse
import re
from pathlib import Path
from datetime import datetime

# 尝试用 hermes 内置的 API 配置
# 如果没有，需要手动设置环境变量
import subprocess

BASE_DIR = Path(__file__).parent.parent
CONTENT_DIR = BASE_DIR / "content"

# 文章模板 - 控制AI生成的输出格式
ARTICLE_PROMPT_TEMPLATE = """You are an expert dog product reviewer for an affiliate website. Write a comprehensive, SEO-optimized product review article in MARKDOWN format.

ARTICLE TOPIC: {topic}
CATEGORY: {category}
TARGET KEYWORD: {keyword}

REQUIRED STRUCTURE (follow exactly):

---
title: {title}
description: {description}
category: {category}
date: {date}
keywords: {keywords}
featured: false
---

[Write 2-3 sentence compelling intro about why this product matters]

---

## Our Top 5 Picks at a Glance

[Summary table with rank, product name placeholder, best for, approximate price]

---

## 1. [Product Name Placeholder] — Best Overall

[2-3 paragraphs: what we like, what could be better, verdict]

[Amazon link button]

---

## 2. [Product Name Placeholder] — Best [Specific Use Case]

[2-3 paragraphs]

[Amazon link button]

---

## 3. [Product Name Placeholder] — Best Budget

[2-3 paragraphs]

[Amazon link button]

---

## 4. [Product Name Placeholder] — Best for [Specific Need]

[2-3 paragraphs]

[Amazon link button]

---

## 5. [Product Name Placeholder] — Best [Another Use Case]

[2-3 paragraphs]

[Amazon link button]

---

## How to Choose the Right [Product Category]

[3-5 practical tips: sizing, features, materials, etc.]

---

## FAQ

### Q: [Common question 1]
**A:** [Clear, helpful answer]

### Q: [Common question 2]
**A:** [Clear, helpful answer]

### Q: [Common question 3]
**A:** [Clear, helpful answer]

---

## The Bottom Line

[2-3 sentence conclusion with clear recommendation and Amazon CTA]

IMPORTANT RULES:
- Write in natural, helpful English — not marketing speak
- Use real-sounding product names (e.g., "Ruffwear Front Range Harness")
- Amazon links use: [Check Price on Amazon →](https://amzn.to/placeholder)
- Every product section MUST have a "Verdict" line
- Article should be 1500-2500 words
- NO generic AI-isms (no "in today's world", "unleash", "pawsome")
- Write like an experienced dog owner who has tested these products
"""


def generate_article(topic: str, keyword: str, category: str) -> str:
    """使用 DeepSeek API 生成文章"""

    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        # Try to load from hermes config
        try:
            result = subprocess.run(
                ["hermes", "config", "get", "providers.deepseek.api_key"],
                capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0 and result.stdout.strip():
                api_key = result.stdout.strip()
        except Exception:
            pass

    if not api_key:
        raise RuntimeError("DEEPSEEK_API_KEY not found. Set it in environment or hermes config.")

    # Build the prompt
    prompt = ARTICLE_PROMPT_TEMPLATE.format(
        topic=topic,
        category=category,
        keyword=keyword,
        title=topic,
        description=f"Looking for the {topic.lower()}? We tested and reviewed the top options for {datetime.now().year}.",
        date=datetime.now().strftime("%Y-%m-%d"),
        keywords=f"{keyword}, {keyword.replace('best ', '')}, {category} review"
    )

    # Call DeepSeek API
    import urllib.request
    import urllib.error

    req = urllib.request.Request(
        "https://api.deepseek.com/v1/chat/completions",
        data=json.dumps({
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": "You are a professional dog product reviewer. Write helpful, authentic-sounding content. Never use generic AI phrasing."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 4000,
        }).encode(),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
    )

    try:
        resp = urllib.request.urlopen(req, timeout=120)
        data = json.loads(resp.read())
        content = data["choices"][0]["message"]["content"]
        return content
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"API error: {e.code} - {e.read().decode()}")


def save_article(content: str, slug: str) -> Path:
    """保存文章到 content/ 目录"""
    filepath = CONTENT_DIR / f"{slug}.md"
    filepath.write_text(content, encoding="utf-8")
    return filepath


def slugify(text: str) -> str:
    """Convert text to URL-friendly slug"""
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_]+', '-', text)
    return text


def main():
    parser = argparse.ArgumentParser(description="Generate dog gear review articles")
    parser.add_argument("topic", help="Article topic, e.g. 'Best Dog Bed for Large Dogs'")
    parser.add_argument("--category", "-c", default="trending",
                       choices=["harnesses", "beds", "collars-leashes", "trending", "guides"])
    parser.add_argument("--keyword", "-k", help="Primary SEO keyword")
    parser.add_argument("--slug", "-s", help="Output filename slug (auto-generated if not provided)")

    args = parser.parse_args()

    if not args.keyword:
        args.keyword = args.topic.lower()

    if not args.slug:
        args.slug = slugify(args.topic)

    print(f"🐕 Generating: {args.topic}")
    print(f"   Category: {args.category}")
    print(f"   Keyword: {args.keyword}")

    content = generate_article(args.topic, args.keyword, args.category)
    filepath = save_article(content, args.slug)

    print(f"✅ Saved: {filepath}")
    print(f"   Words: {len(content.split())}")


if __name__ == "__main__":
    main()
