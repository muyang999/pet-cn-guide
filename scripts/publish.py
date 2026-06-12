"""发布脚本 - 构建站点 + 推送到 GitHub"""
import os, sys, subprocess
from pathlib import Path

SITE_DIR = Path.home() / "hermes-projects" / "dog-gear-site"

def run(cmd, cwd=None):
    result = subprocess.run(cmd, shell=True, cwd=cwd or SITE_DIR,
                          capture_output=True, text=True)
    if result.returncode != 0:
        print(f"ERROR: {cmd}")
        print(result.stderr)
        return False
    return True

def main():
    print("📦 构建站点...")
    if not run(f"{sys.executable} scripts/build.py"):
        return 1
    
    print("📝 Git 提交...")
    run("git add -A")
    result = subprocess.run(
        "git diff --cached --stat", shell=True, cwd=SITE_DIR,
        capture_output=True, text=True
    )
    changes = result.stdout.strip()
    
    if not changes:
        print("  无变更，跳过提交")
        return 0
    
    print(f"  变更:\n{changes}")
    run('git commit -m "📝 内容更新: 新文章发布"')
    
    print("🚀 推送到 GitHub...")
    if not run("git push origin main 2>&1"):
        print("  ⚠️ 推送失败，请检查 GitHub 配置")
        return 1
    
    print("✅ 发布完成！Cloudflare Pages 将自动部署。")
    return 0

if __name__ == "__main__":
    sys.exit(main())
