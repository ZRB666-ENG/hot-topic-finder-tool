# -*- coding: utf-8 -*-
"""
热点选题搜集器配置
"""

# ========== Server酱推送配置 ==========
# 请替换为你自己的SendKey
# 获取地址：https://sct.ftqq.com
SERVERCHAN_SENDKEY = "your_sendkey_here"

# ========== 推送开关 ==========
ENABLE_PUSH = True  # True: 启用推送, False: 仅记录日志

# ========== 定时任务配置 ==========
# 周报推送时间（每周日14:00）
REPORT_SCHEDULE_HOUR = 14
REPORT_SCHEDULE_MINUTE = 0

# 迭代更新时间（每周日19:00）
ITERATION_SCHEDULE_HOUR = 19
ITERATION_SCHEDULE_MINUTE = 0

# ========== 数据存储路径 ==========
DATA_DIR = "data"
USAGE_LOG_FILE = f"{DATA_DIR}/usage_log.json"
FEEDBACK_LOG_FILE = f"{DATA_DIR}/feedback_log.json"
AUDIT_LOG_FILE = f"{DATA_DIR}/audit_log.json"
ITERATION_LOG_FILE = f"{DATA_DIR}/iteration_log.json"

# ========== 自我审查配置 ==========
# 审查维度权重
AUDIT_WEIGHTS = {
    "accuracy": 0.3,      # 准确性权重
    "relevance": 0.25,    # 相关性权重
    "freshness": 0.2,     # 时效性权重
    "usability": 0.25,     # 可用性权重
}

# 自动迭代阈值
ITERATION_THRESHOLD = 0.7  # 当综合评分低于此值时触发自动优化

# ========== 平台配置 ==========
PLATFORMS = ["微博", "知乎", "抖音", "小红书", "百度"]
CATEGORIES = ["科技", "娱乐", "社会", "职场", "财经", "情感", "生活", "体育"]

# ========== 选题生成配置 ==========
DEFAULT_PLATFORM = "小红书"
DEFAULT_TOPIC_COUNT = 5
MAX_TITLE_LENGTH = 30
