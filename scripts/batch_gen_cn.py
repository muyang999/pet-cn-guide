"""批量生成中文宠物用品评测文章"""
import os, sys, json, urllib.request, urllib.error, time

# 读取 API key（环境变量优先，fallback到文件）
api_key = os.environ.get("DEEPSEEK_API_KEY")
if not api_key:
    api_file = os.path.expanduser("~/hermes-projects/dog-gear-site/.apikey")
    if os.path.exists(api_file):
        with open(api_file) as f:
            api_key = f.read().strip()
if not api_key:
    print("ERROR: DEEPSEEK_API_KEY not set")
    sys.exit(1)

ARTICLES = [
    ("小型犬狗粮推荐", "gouliang", "小型犬狗粮推荐"),
    ("大型犬狗粮推荐", "gouliang", "大型犬狗粮"),
    ("天然狗粮品牌推荐", "gouliang", "天然狗粮推荐"),
    ("怎么选狗粮：幼犬成犬老年犬全攻略", "gouliang", "怎么选狗粮"),
    ("大型犬狗窝推荐", "gouwo", "大型犬狗窝"),
    ("小型犬狗窝推荐", "gouwo", "小型犬狗窝"),
    ("四季通用狗窝推荐", "gouwo", "四季通用狗窝"),
    ("狗窝选购指南：材质尺寸全解析", "gouwo", "狗窝选购指南"),
    ("耐咬狗玩具推荐", "wanju", "耐咬狗玩具"),
    ("狗狗互动玩具推荐", "wanju", "互动狗玩具"),
    ("幼犬玩具推荐", "wanju", "幼犬玩具"),
    ("狗狗益智玩具推荐", "wanju", "狗狗益智玩具"),
    ("狗狗磨牙棒推荐", "lingshi", "狗狗磨牙棒"),
    ("狗狗训练零食推荐", "lingshi", "狗狗训练零食"),
    ("天然狗零食推荐", "lingshi", "天然狗零食"),
    ("狗狗零食怎么选", "lingshi", "狗狗零食选购"),
    ("大型犬牵引绳推荐", "xiangquan", "大型犬牵引绳"),
    ("小型犬胸背带推荐", "xiangquan", "小型犬胸背带"),
    ("防爆冲牵引绳推荐", "xiangquan", "防爆冲牵引绳"),
    ("自动伸缩牵引绳推荐", "xiangquan", "自动伸缩牵引绳"),
]

OUT_DIR = os.path.expanduser("~/hermes-projects/pet-cn-site/content")
os.makedirs(OUT_DIR, exist_ok=True)

def gen_prompt(topic, category, keyword):
    return f"""你是一个专业的宠物用品评测作者，为一个中文宠物用品评测网站写文章。用Markdown格式输出。

主题：{topic}
分类：{category}
关键词：{keyword}

格式要求：

---
title: {topic}（2025最新推荐）
description: 正在找{keyword}？我们实测了市面上最热门的几款，帮你选出最适合的那一个。
category: {category}
date: 2025-06-12
keywords: {keyword}, 宠物用品, 狗用品推荐
featured: false
---

[2-3句话的引言，说明这类产品的重要性]

---

## 5款推荐一览

| 排名 | 产品 | 适合 | 参考价 |
|------|------|------|--------|
| 1 | [产品名] | 综合最佳 | ¥XX |
| 2 | [产品名] | 性价比之选 | ¥XX |
| 3 | [产品名] | 高端推荐 | ¥XX |
| 4 | [产品名] | [特定需求] | ¥XX |
| 5 | [产品名] | 入门选择 | ¥XX |

---

## 1. [产品名] — 综合最佳
[3段：特点、优点、小缺点、总结评价]
[查看详情 →](https://s.click.taobao.com/placeholder)

## 2. [产品名] — 性价比之选
[2-3段 + 评价]
[查看详情 →](https://s.click.taobao.com/placeholder)

## 3. [产品名] — 高端推荐
[2-3段 + 评价]
[查看详情 →](https://s.click.taobao.com/placeholder)

## 4. [产品名] — [特定需求]
[2-3段 + 评价]
[查看详情 →](https://s.click.taobao.com/placeholder)

## 5. [产品名] — 入门选择
[2-3段 + 评价]
[查看详情 →](https://s.click.taobao.com/placeholder)

---

## 怎么选[产品类别]
[4-5条实用建议]

---

## 常见问题

### Q: [常见问题]
**答：** [回答]

### Q: [常见问题]
**答：** [回答]

---

## 总结
[2-3句话总结 + 推荐]

---

写作要求：
- 1000-2000字
- 语气真实、接地气，像一个有经验的狗主人
- 每个产品有明确的优缺点和评价
- 不要用AI腔（不要"颠覆性""黑科技""划时代"）
- 产品名使用市面上真实存在的品牌（如疯狂小狗、麦富迪、皇家、冠能、伯纳天纯等）
- 价格参考中国市场价格（通常几十到几百元）
- 淘宝链接用 https://s.click.taobao.com/placeholder 占位"""

def gen_one(topic, category, keyword):
    slug = topic.replace(" ", "-").replace("（", "").replace("）", "").replace("：", "")
    prompt = gen_prompt(topic, category, keyword)

    req = urllib.request.Request(
        "https://api.deepseek.com/v1/chat/completions",
        data=json.dumps({
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": "你是一个专业的中国宠物用品评测作者，写真实、接地气的中文内容。"},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 3000,
        }).encode(),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    )

    resp = urllib.request.urlopen(req, timeout=120)
    data = json.loads(resp.read())
    content = data["choices"][0]["message"]["content"]

    filepath = os.path.join(OUT_DIR, f"{slug}.md")
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    return slug, len(content)

total = len(ARTICLES)
for i, (topic, cat, kw) in enumerate(ARTICLES, 1):
    try:
        slug, words = gen_one(topic, cat, kw)
        print(f"[{i}/{total}] {slug} ({words}字)")
    except Exception as e:
        print(f"[{i}/{total}] 失败: {topic} - {e}")
    if i < total:
        time.sleep(1)

print(f"\n完成！共{total}篇")
