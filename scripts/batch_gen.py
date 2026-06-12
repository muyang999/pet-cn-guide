"""批量生成所有文章 - 一次性产出20篇"""
import os, sys, json, urllib.request, urllib.error, time

# 读取 API key（从文件或环境变量）
_api_key_file = os.path.expanduser("~/hermes-projects/dog-gear-site/.apikey")
API_KEY = None
if os.path.exists(_api_key_file):
    with open(_api_key_file) as f:
        API_KEY = f.read().strip()
if not API_KEY:
    API_KEY = os.environ.get("DEEPSEEK_API_KEY")
if not API_KEY:
    print("ERROR: API key not found in file or env")
    sys.exit(1)

ARTICLES = [
    # Dog Harnesses (3 more)
    ("Best No Pull Dog Harness for Large Dogs", "harnesses", "best no pull dog harness for large dogs"),
    ("Best Dog Harness for Hiking and Running", "harnesses", "best dog harness for hiking"),
    ("How to Choose the Right Dog Harness", "harnesses", "how to choose dog harness"),

    # Dog Beds (3 more)
    ("Best Cooling Dog Bed for Summer", "beds", "best cooling dog bed"),
    ("Best Chew Proof Dog Bed", "beds", "best chew proof dog bed"),
    ("Dog Bed Size Guide by Breed", "beds", "dog bed size guide"),

    # Collars & Leashes (3)
    ("Best Dog Training Collar", "collars-leashes", "best dog training collar"),
    ("Best Hands Free Dog Leash for Running", "collars-leashes", "best hands free dog leash"),
    ("Best Reflective Dog Collar for Night Walks", "collars-leashes", "best reflective dog collar"),

    # Trending Products (5)
    ("Best Dog Car Seat for Safe Travel", "trending", "best dog car seat"),
    ("Best Slow Feeder Dog Bowl", "trending", "best slow feeder dog bowl"),
    ("Best Dog Backpack Carrier for Hiking", "trending", "best dog backpack carrier"),
    ("Best Dog Stroller for Small Dogs", "trending", "best dog stroller for small dogs"),
    ("Best AirTag Dog Collar Holder", "trending", "best airtag dog collar holder"),

    # Guides (4)
    ("How to Measure Your Dog for a Harness", "guides", "how to measure dog for harness"),
    ("Best Gifts for Dog Owners", "guides", "best gifts for dog owners"),
    ("Dog Car Safety Guide", "guides", "dog car safety guide"),
    ("Ultimate Dog Hiking Gear Checklist", "guides", "dog hiking gear checklist"),
]

OUT_DIR = os.path.expanduser("~/hermes-projects/dog-gear-site/content")

def gen_prompt(topic, category, keyword):
    return f"""You are an expert dog product reviewer for an affiliate website. Write a comprehensive, SEO-optimized article in MARKDOWN format.

TOPIC: {topic}
CATEGORY: {category}
KEYWORD: {keyword}

FORMAT (follow exactly):
---
title: {topic} in 2025 - Top 5 Picks
description: Looking for the {topic.lower()}? We tested and reviewed the best options for this year.
category: {category}
date: 2025-06-12
keywords: {keyword}, best {category}, dog gear, pet supplies
featured: false
---

[2-3 sentence intro]

---

## Our Top 5 Picks at a Glance

| Rank | Product | Best For | Approx Price |
|------|---------|----------|-------------|
| 1 | [product name] | Overall best | $XX |
| 2 | [product name] | Budget pick | $XX |
| 3 | [product name] | Premium choice | $XX |
| 4 | [product name] | Best for [specific] | $XX |
| 5 | [product name] | Best value | $XX |

---

## 1. [Product Name] - Best Overall
[2-3 paragraphs + verdict]
[Check Price on Amazon ->](https://amzn.to/placeholder)

## 2. [Product Name] - Best Budget
[2-3 paragraphs + verdict]
[Check Price on Amazon ->](https://amzn.to/placeholder)

## 3. [Product Name] - Premium Pick
[2-3 paragraphs + verdict]
[Check Price on Amazon ->](https://amzn.to/placeholder)

## 4. [Product Name] - Best for [specific need]
[2-3 paragraphs + verdict]
[Check Price on Amazon ->](https://amzn.to/placeholder)

## 5. [Product Name] - Best Value
[2-3 paragraphs + verdict]
[Check Price on Amazon ->](https://amzn.to/placeholder)

---

## How to Choose the Right [Product Category]
[4-5 practical tips]

---

## FAQ
### Q: [common question]
**A:** [answer]

### Q: [another question]
**A:** [answer]

### Q: [third question]
**A:** [answer]

---

## The Bottom Line
[2-3 sentence recommendation + Amazon CTA]

RULES:
- 1000-2000 words
- Natural, helpful tone (like a real dog owner)
- Every product has a clear verdict
- NO AI cliches: no "unleash", "pawsome", "game-changer", "in today's world"
- Product names should sound real and specific
- Write genuine, useful content"""

def generate_one(topic, category, keyword):
    slug = topic.lower().replace(" ", "-").replace("'", "").replace(",", "")
    prompt = gen_prompt(topic, category, keyword)

    req = urllib.request.Request(
        "https://api.deepseek.com/v1/chat/completions",
        data=json.dumps({
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": "You write helpful, authentic dog product reviews."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 3000,
        }).encode(),
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    )

    resp = urllib.request.urlopen(req, timeout=120)
    data = json.loads(resp.read())
    content = data["choices"][0]["message"]["content"]

    filepath = os.path.join(OUT_DIR, f"{slug}.md")
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

    return slug, len(content.split())

# Run
total = len(ARTICLES)
for i, (topic, cat, kw) in enumerate(ARTICLES, 1):
    try:
        slug, words = generate_one(topic, cat, kw)
        print(f"[{i}/{total}] {slug} ({words}w)")
    except Exception as e:
        print(f"[{i}/{total}] FAIL: {topic} - {e}")
    if i < total:
        time.sleep(1)  # Rate limit

print(f"\nDone! {total} articles attempted.")
