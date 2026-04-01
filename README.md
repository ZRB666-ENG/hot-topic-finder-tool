# 热点选题搜集器 🔥

> 新媒体运营必备！自动搜集全网热点，生成爆款选题推荐

[![MIT License](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)

---

## ⭐ 功能特点

| 功能 | 说明 |
|------|------|
| 📊 多平台热点搜集 | 微博、知乎、抖音、小红书、百度 |
| ✍️ 爆款选题生成 | 自动生成适配不同平台的标题和大纲 |
| 🤖 自我审查 | 自动评估技能表现（准确性、相关性、时效性、可用性） |
| 🔄 自动迭代 | 根据审查结果持续优化选题质量 |
| 📈 周报生成 | 每周自动生成热点复盘报告 |
| 💬 微信推送 | 通过Server酱推送到微信 |

---

## 🚀 快速安装

### 方法1：从WorkBuddy技能市场安装（推荐）
1. 打开 WorkBuddy → 技能市场
2. 搜索「热点选题搜集器」
3. 点击安装

### 方法2：手动安装
```bash
# 克隆仓库
git clone https://github.com/jiga-studio/hot-topic-finder.git

# 进入目录
cd hot-topic-finder

# 安装依赖
pip install requests
```

---

## ⚙️ 配置

### 1. 配置SendKey（用于微信推送）

1. 打开 https://sct.ftqq.com
2. 微信扫码登录
3. 点击「发送Key」获取SendKey
4. 打开 `config.py`，替换：
```python
SERVERCHAN_SENDKEY = "你的SendKey"
```

### 2. 设置定时任务（可选）

在 WorkBuddy 自动化功能中设置：
- 每周日 14:00 → `python main.py report --push`
- 每周日 19:00 → `python main.py all`

---

## 📖 使用方法

### 对话触发
```
"找热点"
"今日热点选题"
"帮我搜集热点"
```

### 命令行运行
```bash
python main.py hot      # 搜集热点
python main.py report   # 生成周报
python main.py audit    # 执行审查
python main.py all      # 完整流程
```

---

## 📁 文件结构

```
热点选题搜集器/
├── SKILL.md              # 技能定义文件
├── main.py              # 主入口程序
├── hot_topic_finder.py   # 热点搜集主程序
├── usage_tracker.py     # 使用数据追踪
├── self_audit.py        # 自我审查模块
├── weekly_report.py     # 周报生成器
├── push_notification.py # 推送通知模块
├── config.py            # 配置文件
└── requirements.txt     # 依赖包
```

---

## 🔒 安全保证

- ✅ 代码开源，透明可查
- ✅ 无恶意依赖
- ✅ 数据仅本地存储
- ✅ 无数据外传

---

## 📄 许可证

MIT License

---

## 📞 联系作者

**鸡嘎工作室** 🐔

| 链接 | 地址 |
|------|------|
| GitHub 仓库 | 👈 替换为你的仓库地址 |
| 问题反馈 | 👈 替换为你的 Issues 地址 |
| 作者邮箱 | 👈 替换为你的邮箱 |

---

## 🚀 上传到 GitHub

```bash
# 1. 初始化 Git 仓库
cd ~/.workbuddy/skills/热点选题搜集器
git init

# 2. 添加所有文件
git add .

# 3. 提交
git commit -m "feat: 热点选题搜集器 v3.0.0"

# 4. 添加远程仓库（替换为你的仓库地址）
git remote add origin https://github.com/你的用户名/hot-topic-finder.git

# 5. 推送
git push -u origin main
```

---

*如果这个技能对你有帮助，欢迎 ⭐ Star 和分享！*
