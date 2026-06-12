"""自动化流水线 - 生成文章 + 构建 + 发布"""
import os, sys, subprocess
from pathlib import Path
from datetime import datetime

SITE_DIR = Path.home() / "hermes-projects" / "dog-gear-site"
VENV_PYTHON = str(Path.home() / "AppData/Local/hermes/hermes-agent/venv/Scripts/python")

# 内容日历 - 每周生成的主题
WEEKLY_TOPICS = {
    1: ("Best Dog Harness for Large Breeds", "harnesses", "best dog harness for large breeds"),
    2: ("Best Dog Bed for Small Dogs", "beds", "best dog bed for small dogs"),
    3: ("Best Dog GPS Tracker Collar", "collars-leashes", "best dog gps tracker collar"),
    4: ("Best Dog Cooling Vest for Summer", "trending", "best dog cooling vest"),
    5: ("Best Dog Harness for French Bulldogs", "harnesses", "best dog harness for french bulldogs"),
    6: ("Best Elevated Dog Bed", "beds", "best elevated dog bed"),
    7: ("Best Dog Life Jacket", "trending", "best dog life jacket"),
    8: ("How to Introduce a Harness to Your Dog", "guides", "how to introduce harness to dog"),
    9: ("Best Dog Sweater for Winter", "trending", "best dog sweater for winter"),
    10: ("Best Dog Training Treats Pouch", "collars-leashes", "best dog training treats pouch"),
}

def get_week_number():
    """计算从启动日(2025-06-12)开始的周数"""
    start = datetime(2025, 6, 12)
    now = datetime.now()
    delta = now - start
    return delta.days // 7 + 1

def run(cmd):
    result = subprocess.run(cmd, shell=True, cwd=SITE_DIR,
                          capture_output=True, text=True)
    print(result.stdout)
    if result.returncode != 0:
        print(f"ERROR: {result.stderr}")
        return False
    return result.stdout

def main():
    week = get_week_number()
    print(f"📅 Week {week} automation")
    
    # 1. 生成新文章
    if week in WEEKLY_TOPICS:
        topic, cat, kw = WEEKLY_TOPICS[week]
        print(f"📝 生成: {topic}")
        run(f'{VENV_PYTHON} scripts/gen.py "{topic}" {cat} "{kw}"')
    else:
        # 循环使用话题
        idx = ((week - 1) % len(WEEKLY_TOPICS)) + 1
        topic, cat, kw = WEEKLY_TOPICS[idx]
        print(f"📝 生成 (循环): {topic}")
        run(f'{VENV_PYTHON} scripts/gen.py "{topic}" {cat} "{kw}"')
    
    # 2. 构建站点
    print("📦 构建...")
    run(f"{sys.executable} scripts/build.py")
    
    # 3. 推送
    print("🚀 推送...")
    run("git add -A")
    r = subprocess.run("git diff --cached --stat", shell=True, cwd=SITE_DIR,
                      capture_output=True, text=True)
    if r.stdout.strip():
        run('git commit -m "📝 自动化发布 Week {}"'.format(week))
        run("git push origin main")
    
    print("✅ 自动化完成")

if __name__ == "__main__":
    main()
