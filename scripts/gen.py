"""Simple article generator using DeepSeek API"""
import os, json, sys, urllib.request, urllib.error

api_key = os.environ.get("DEEPSEEK_API_KEY")
if not api_key:
    print("ERROR: DEEPSEEK_API_KEY env var not set")
    sys.exit(1)

topic = sys.argv[1] if len(sys.argv) > 1 else "Best Dog Bed for Large Dogs"
category = sys.argv[2] if len(sys.argv) > 2 else "beds"
keyword = sys.argv[3] if len(sys.argv) > 3 else topic.lower()

slug = topic.lower().replace(" ", "-").replace("'", "")

prompt = f"""You are an expert dog product reviewer for an affiliate website. Write a comprehensive, SEO-optimized product review article in MARKDOWN format.

ARTICLE TOPIC: {topic}
CATEGORY: {category}
TARGET KEYWORD: {keyword}

REQUIRED STRUCTURE:

---
title: {topic} in 2025 - Top 5 Picks
description: Looking for the {topic.lower()}? We tested and ranked the top 5 options this year.
category: {category}
date: 2025-06-12
keywords: {keyword}, best {category}, dog gear review
featured: false
---

[2-3 sentence compelling intro about why this product matters]

---

## Our Top 5 Picks at a Glance

| Rank | Product | Best For | Approx Price |
|------|---------|----------|-------------|
| 1 | [product] | Overall best | $XX |
| 2 | [product] | Budget pick | $XX |
| 3 | [product] | Premium choice | $XX |
| 4 | [product] | Best for [specific] | $XX |
| 5 | [product] | Best value | $XX |

---

## 1. [Product Name] - Best Overall
[3 paragraphs about features, pros, cons, and a clear verdict]
[Check Price on Amazon ->](https://amzn.to/placeholder)

## 2. [Product Name] - Best Budget
[2-3 paragraphs + verdict]
[Check Price on Amazon ->](https://amzn.to/placeholder)

## 3. [Product Name] - Premium Pick
[2-3 paragraphs + verdict]
[Check Price on Amazon ->](https://amzn.to/placeholder)

## 4. [Product Name] - Best for [Specific Need]
[2-3 paragraphs + verdict]
[Check Price on Amazon ->](https://amzn.to/placeholder)

## 5. [Product Name] - Best Value
[2-3 paragraphs + verdict]
[Check Price on Amazon ->](https://amzn.to/placeholder)

---

## How to Choose the Right [Product Category]
[4-5 practical, genuinely helpful tips]

---

## FAQ
### Q: [Common question people ask]
**A:** [Clear, helpful answer]

### Q: [Another common question]
**A:** [Clear, helpful answer]

### Q: [Third common question]
**A:** [Clear, helpful answer]

---

## The Bottom Line
[Clear 2-3 sentence recommendation with CTA]

CRITICAL RULES:
- Write 1500-2500 words
- Natural, authentic tone - like a real dog owner, NOT a marketer
- Every product section MUST have a clear verdict
- ZERO AI cliches: no "unleash", "pawsome", "game-changer", "in today's world", "revolutionize"
- Product names should sound real and specific
- Write genuinely helpful content - imagine a friend asking for advice
- Use markdown formatting properly
"""

print(f"Generating: {topic}")

req = urllib.request.Request(
    "https://api.deepseek.com/v1/chat/completions",
    data=json.dumps({
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "You are a helpful dog product reviewer. Write authentic, genuinely useful content in natural English."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7,
        "max_tokens": 4000,
    }).encode(),
    headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
)

try:
    resp = urllib.request.urlopen(req, timeout=120)
    data = json.loads(resp.read())
    content = data["choices"][0]["message"]["content"]

    out_dir = os.path.expanduser("~/hermes-projects/dog-gear-site/content")
    os.makedirs(out_dir, exist_ok=True)
    filepath = os.path.join(out_dir, f"{slug}.md")

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"OK: {filepath} ({len(content.split())} words)")
except urllib.error.HTTPError as e:
    print(f"API ERROR: {e.code}")
    print(e.read().decode()[:500])
    sys.exit(1)
