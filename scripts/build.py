"""
宠物用品指南 - 中文静态站构建器
"""
import os, re, shutil
from datetime import datetime
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
import markdown

BASE_DIR = Path(__file__).parent.parent
CONTENT_DIR = BASE_DIR / "content"
OUTPUT_DIR = BASE_DIR / "output"
TEMPLATE_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

CATEGORIES = {
    "gouliang": {"name": "狗粮", "slug": "gouliang", "icon": "🦴"},
    "gouwo": {"name": "狗窝", "slug": "gouwo", "icon": "🛏"},
    "wanju": {"name": "玩具", "slug": "wanju", "icon": "🎾"},
    "lingshi": {"name": "零食", "slug": "lingshi", "icon": "🍖"},
    "xiangquan": {"name": "牵引绳", "slug": "xiangquan", "icon": "🦮"},
}

SITE = {"name": "宠物用品指南", "tagline": "客观评测，帮你选对宠物用品", "url": "", "year": datetime.now().year}

def parse_front_matter(content):
    meta = {}
    body = content
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            for line in parts[1].strip().split("\n"):
                if ":" in line:
                    key, val = line.split(":", 1)
                    key = key.strip()
                    val = val.strip()
                    if val.startswith("[") and val.endswith("]"):
                        val = [v.strip().strip('"').strip("'") for v in val[1:-1].split(",")]
                    meta[key] = val
            body = parts[2].strip()
    return meta, body

def load_articles():
    articles = []
    for md_file in sorted(CONTENT_DIR.glob("*.md"), reverse=True):
        content = md_file.read_text(encoding="utf-8")
        meta, body = parse_front_matter(content)
        cat = CATEGORIES.get(meta.get("category", "gouliang"), {"name": meta.get("category", ""), "icon": "📄"})
        articles.append({
            "slug": md_file.stem,
            "title": meta.get("title", md_file.stem),
            "description": meta.get("description", ""),
            "category": meta.get("category", "gouliang"),
            "date": meta.get("date", datetime.now().strftime("%Y-%m-%d")),
            "featured": meta.get("featured", "false") == "true",
            "html": markdown.markdown(body, extensions=['extra']),
            "category_name": cat["name"],
            "category_icon": cat["icon"],
        })
    return articles

def render(template_name, context, output_path):
    env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))
    html = env.get_template(template_name).render(**context, site=SITE, categories=CATEGORIES)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")

def build():
    print("🐶 构建宠物用品指南...")
    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)
    OUTPUT_DIR.mkdir()

    css_dir = OUTPUT_DIR / "css"
    shutil.copytree(STATIC_DIR / "css", css_dir)
    
    articles = load_articles()
    print(f"  加载 {len(articles)} 篇文章")

    render("home.html", {"title": f"{SITE['name']} - {SITE['tagline']}", "description": SITE['tagline'], "content": "", "articles": articles, "featured": [a for a in articles if a.get("featured")]}, OUTPUT_DIR / "index.html")

    for a in articles:
        render("article.html", {"title": f"{a['title']} - {SITE['name']}", "description": a['description'], "content": a['html'], "article": a, "related": [x for x in articles if x['slug'] != a['slug'] and x['category'] == a['category']][:3]}, OUTPUT_DIR / a['slug'] / "index.html")

    for slug, cat in CATEGORIES.items():
        cat_articles = [a for a in articles if a['category'] == slug]
        if cat_articles:
            render("category.html", {"title": f"{cat['name']} - {SITE['name']}", "description": f"{cat['name']}评测与推荐", "content": "", "cat": cat, "articles": cat_articles}, OUTPUT_DIR / "category" / slug / "index.html")

    print(f"✅ 构建完成 → {OUTPUT_DIR}")

if __name__ == "__main__":
    build()
