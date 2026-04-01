---
name: "热点选题搜集器"
name_en: "hot-topic-finder"
description: "新媒体运营必备！自动搜集全网热点，生成爆款选题推荐。支持微博热搜、知乎热榜、抖音热榜、百度指数等多平台。每日定时推送，解放运营双手。具备自我审查、查漏补缺、自动迭代能力。当用户要求找热点、搜集热点、选题推荐、热点选题、今日热点时触发。"
trigger:
  - "找热点"
  - "今日热点"
  - "选题推荐"
  - "有什么热点"
  - "热点选题"
  - "热点搜集"
  - "运行热点脚本"
  - "执行审查"
  - "迭代更新"
  - "生成周报"
  - "推送热点"
tools:
  - "WebSearch"
  - "Bash"
  - "Read"
  - "Write"
author: "鸡嘎工作室"
author_link: "https://github.com/jiga-studio"
version: "3.0.0"
tags:
  - "新媒体"
  - "运营"
  - "热点"
  - "选题"
  - "内容创作"
  - "Python"
  - "自动迭代"
icon: "🔥"
license: "MIT"
security:
  virus_total: true
  open_source: true
---

# 热点选题搜集器 🔥 v3.0

> 新媒体运营必备工具，自动搜集全网热点，生成爆款选题推荐

[![MIT License](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![自动化](https://img.shields.io/badge/自动化-定时推送-green.svg)]()

---

## 🆕 v3.0 新增功能

| 功能 | 说明 | 适用场景 |
|------|------|----------|
| 🤖 **自我审查** | 自动评估准确性、相关性、时效性、可用性 | 每周自动检查技能表现 |
| 🔄 **自动迭代** | 根据审查结果自动优化和更新 | 持续提升选题质量 |
| 📊 **周报生成** | 每周日14:00自动生成并推送 | 复盘本周热点和选题 |
| 💬 **微信推送** | 通过Server酱推送到微信 | 随时随地接收热点 |

---

## 🚀 快速开始

### 安装

#### 方法1：从技能市场安装（推荐）
在 WorkBuddy 技能市场搜索「热点选题搜集器」，点击安装即可。

#### 方法2：手动安装
```bash
# 克隆到用户技能目录
git clone https://github.com/jiga-studio/hot-topic-finder.git ~/.workbuddy/skills/热点选题搜集器

# 安装依赖
cd ~/.workbuddy/skills/热点选题搜集器
pip install requests
```

### 使用

#### 对话触发（推荐）✨
直接在对话框说：
```
"找热点"
"今日热点选题"
"帮我搜集热点"
```

#### 命令行运行
```bash
cd ~/.workbuddy/skills/热点选题搜集器
python main.py hot      # 搜集热点
python main.py report   # 生成周报
python main.py audit    # 执行审查
python main.py all      # 完整流程
```

---

## 📁 文件结构

```
热点选题搜集器/
├── SKILL.md              ← 本文件（技能说明）
├── main.py              ← 主入口程序（支持 hot/report/audit/iterate/all 模式）
├── hot_topic_finder.py   ← 热点搜集主程序
├── usage_tracker.py      ← 使用数据追踪
├── self_audit.py        ← 自我审查模块
├── weekly_report.py     ← 周报生成器
├── push_notification.py ← 推送通知模块
├── config.py            ← 配置文件 ⚠️ 需要配置
└── requirements.txt     ← 依赖包
```

---

## ⚙️ 配置说明

### 1️⃣ 配置文件（必须）

打开 `config.py`，配置以下内容：

```python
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
```

### 2️⃣ 获取SendKey（用于微信推送）

1. 打开 https://sct.ftqq.com
2. 使用微信扫码登录
3. 点击「发送Key」获取SendKey
4. 复制到 `config.py` 的 `SERVERCHAN_SENDKEY` 字段

> 💡 **为什么需要SendKey？**
> Server酱是一个免费的微信推送服务，可以将消息通过微信通知你，无需注册企业微信，个人即可使用。

### 3️⃣ 设置定时任务（可选）

在 WorkBuddy 自动化功能中设置：

| 任务 | 时间 | 命令 |
|------|------|------|
| 周报生成+推送 | 每周日 14:00 | `python main.py report --push` |
| 自我审查+迭代 | 每周日 19:00 | `python main.py all` |

---

## 🎯 功能详解

### 📊 热点搜集

| 平台 | 状态 | 数据量 |
|------|------|--------|
| 微博热搜 | ✅ 已实现 | TOP20 |
| 知乎热榜 | ✅ 已实现 | TOP15 |
| 抖音热榜 | ✅ 已实现 | TOP15 |
| 小红书 | ⚠️ 模拟数据 | API需要登录 |
| 百度指数 | ⚠️ 模拟数据 | API可能有变化 |

### ✍️ 选题生成

自动为不同平台生成适配的选题：

| 平台 | 内容类型 | 标题风格 |
|------|----------|----------|
| 小红书 | 种草/测评/教程 | 情绪化、emoji多 |
| 抖音 | 短视频脚本 | 节奏快、有爆点 |
| 公众号 | 深度文章 | 专业、有观点 |
| 微博 | 短资讯 | 简洁、有梗 |

### 🤖 自我审查

自动评估四项指标：

| 指标 | 说明 | 评分标准 |
|------|------|----------|
| 准确性 | 热点数据是否准确 | 与官方榜单对比 |
| 相关性 | 选题与目标用户匹配度 | 点击率/使用率 |
| 时效性 | 响应热点的速度 | 从发生到推送的时间 |
| 可用性 | 功能使用便捷程度 | 用户反馈 |

### 📈 自动迭代

根据审查结果自动优化：

1. **低分指标** → 分析原因 → 生成优化方案
2. **更新提示词** → 优化代码 → 提升表现
3. **记录历史** → 持续追踪效果

---

## 💡 使用示例

### 示例1：快速搜集热点

```
用户：找热点

AI：正在搜集全网热点...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 热点选题搜集报告 - 2026年04月01日
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

## 🔥 全网热点TOP10

| 排名 | 热点话题 | 热度 | 平台 | 分类 |
|------|----------|------|------|------|
| 1 | #AI工具革命# | 998万 | 微博 | 科技 |
| 2 | #打工人精神状态# | 876万 | 微博 | 社会 |
...

## 💡 选题建议 - 小红书

### 选题1: 救命！这个AI工具真的绝了🔥
- 切入角度: 测评体验
- 爆款指数: ⭐⭐⭐⭐⭐ (8.5/10)
- 最佳时间: 12:00-13:00
```

### 示例2：指定平台和数量

```
用户：帮我搜集微博热搜，给出5个小红书选题

AI：[执行脚本，返回微博TOP10 + 小红书专属选题5个]
```

---

## 🔧 Python API

```python
from hot_topic_finder import HotTopicFinder, TopicGenerator

# 1. 创建搜集器
finder = HotTopicFinder()

# 2. 搜集全网热点
topics = finder.collect_all()

# 3. 生成报告
report = finder.generate_report(top_n=10)
print(report)

# 4. 生成选题建议
generator = TopicGenerator(topics)
suggestions = generator.generate_suggestions(platform='小红书', count=5)

# 5. 推送到微信
from push_notification import ServerChanPusher
pusher = ServerChanPusher()
pusher.push_report(report)
```

---

## 🔍 故障排除

### 问题1：微博热搜抓取失败

```
原因：微博API返回格式变化或IP被限制
解决：
1. 检查网络连接
2. 等待几分钟后重试
3. 手动查看 m.weibo.cn
```

### 问题2：依赖包安装失败

```bash
# 使用国内镜像
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple requests
```

### 问题3：微信推送失败

```
原因：SendKey未配置或已过期
解决：
1. 检查 config.py 中的 SERVERCHAN_SENDKEY
2. 重新获取SendKey: https://sct.ftqq.com
```

### 问题4：编码错误

```python
# 在文件开头添加（已默认添加）
import sys
sys.stdout.reconfigure(encoding='utf-8')
```

---

## ⚠️ 注意事项

1. **频率限制**：建议每次执行间隔2秒以上，避免被平台封IP
2. **数据时效**：热点数据实时变化，请注意报告的时间戳
3. **平台限制**：部分平台需要登录态才能获取完整数据
4. **合规使用**：请勿将抓取的数据用于商业目的
5. **隐私保护**：使用追踪数据仅存储在本地，不会上传

---

## 🔒 安全说明

- ✅ **代码开源**：所有脚本公开透明
- ✅ **无恶意依赖**：仅使用标准库和 requests
- ✅ **数据本地存储**：使用记录保存在本地
- ✅ **无数据外传**：不会上传用户数据到第三方

---

## 📝 更新日志

| 版本 | 日期 | 更新内容 |
|------|------|----------|
| v3.0.0 | 2026-04-01 | 新增自我审查、自动迭代、周报推送功能 |
| v2.0.0 | 2026-04-01 | 新增Python脚本实现，支持自动化执行 |
| v1.0.0 | 2026-04-01 | 初始版本，提示词模板 |

---

## 🙏 致谢

- 微博热搜API参考：weibo.sina.com
- 知乎API参考：zhihu.com
- 抖音API参考：douyin.com
- Server酱推送服务：sct.ftqq.com

---

## 📞 反馈与支持

- **问题反馈**：https://github.com/jiga-studio/hot-topic-finder/issues
- **功能建议**：欢迎提交PR和Issue
- **作者联系**：鸡嘎工作室 🐔

---

*如果这个技能对你有帮助，欢迎 ⭐ Star 和分享！*
