"""
热点选题搜集器 - 配置文件模板
=========================================
复制此文件为 config.py，然后填入你的配置

获取 SendKey：
1. 打开 https://sct.ftqq.com
2. 微信扫码登录
3. 点击「发送Key」获取SendKey
=========================================
"""

# ===== Server酱配置 =====
# 用于推送周报到微信
SERVERCHAN_SENDKEY = "your_sendkey_here"  # 👈 替换为你的SendKey

# ===== 热点搜集配置 =====
DEFAULT_PLATFORMS = ["微博", "知乎", "抖音", "小红书", "百度"]
DEFAULT_TOP_N = 10
REQUEST_INTERVAL = 2  # 请求间隔（秒），避免被封

# ===== 定时任务开关 =====
ENABLE_AUTO_PUSH = True   # 自动推送周报
ENABLE_AUTO_AUDIT = True   # 自动审查

# ===== 数据存储 =====
DATA_DIR = "data"          # 数据存储目录

# ===== 自我审查配置 =====
AUDIT_THRESHOLD = 0.7      # 评分阈值，低于此值触发迭代
