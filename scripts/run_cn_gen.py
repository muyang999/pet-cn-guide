"""Wrapper: 从 hermes .env 读取 DeepSeek key 并运行批量生成"""
import os, sys

# 读取 DeepSeek API key
hermes_home = os.environ.get("HERMES_HOME", os.path.expanduser("~/.hermes"))
env_file = os.path.join(hermes_home, ".env")

key = None
with open(env_file, "r") as f:
    for line in f:
        if line.startswith("DEEPSEEK_"):
            key = line.split("=", 1)[1].strip().strip('"').strip("'")
            break

if not key:
    print("ERROR: API key not found in .env")
    sys.exit(1)

os.environ["DEEPSEEK_API_KEY"] = key
print(f"API key loaded ({len(key)} chars)")

# 在新进程中运行批量生成（设置好环境变量后）
import subprocess
result = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "batch_gen_cn.py")],
                       env={**os.environ, "DEEPSEEK_API_KEY": key})
sys.exit(result.returncode)
