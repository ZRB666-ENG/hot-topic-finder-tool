#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
热点选题搜集器 - Python实现版
功能：自动搜集全网热点，生成爆款选题推荐
作者：鸡嘎工作室
版本：2.0.0
"""

import json
import time
import logging
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class HotTopic:
    """热点话题数据类"""
    title: str           # 话题标题
    rank: int            # 排名
    hot_value: str        # 热度值
    platform: str         # 来源平台
    category: str         # 话题分类
    trend: str            # 趋势：up/down/stable
    url: str              # 话题链接
    tags: List[str]       # 标签


@dataclass
class TopicSuggestion:
    """选题建议数据类"""
    topic: str            # 选题主题
    angle: str            # 切入角度
    title: str            # 推荐标题
    platform: str         # 适合平台
    content_type: str     # 内容类型
    outline: List[str]    # 内容大纲
    tags: List[str]       # 推荐标签
    best_time: str        # 最佳发布时间
    breakout_score: float # 爆款指数 (0-10)


class HotTopicFinder:
    """热点选题搜集器主类"""

    def __init__(self):
        self.platforms = {
            'weibo': WeiboSpider(),
            'zhihu': ZhihuSpider(),
            'douyin': DouyinSpider(),
            'xiaohongshu': XiaohongshuSpider(),
            'baidu': BaiduSpider(),
        }
        self.topics: List[HotTopic] = []

    def collect_all(self) -> List[HotTopic]:
        """搜集所有平台热点"""
        logger.info("开始搜集全网热点...")

        all_topics = []

        for platform_name, spider in self.platforms.items():
            try:
                logger.info(f"正在抓取 {platform_name} ...")
                topics = spider.fetch()
                all_topics.extend(topics)
                logger.info(f"{platform_name} 获取到 {len(topics)} 条热点")
            except Exception as e:
                logger.warning(f"{platform_name} 抓取失败: {e}")

        # 按热度排序
        all_topics.sort(key=lambda x: self._parse_hot_value(x.hot_value), reverse=True)

        # 更新排名
        for i, topic in enumerate(all_topics):
            topic.rank = i + 1

        self.topics = all_topics
        return all_topics

    def _parse_hot_value(self, hot_str: str) -> int:
        """解析热度值为数字"""
        try:
            if '万' in hot_str:
                return int(float(hot_str.replace('万', '')) * 10000)
            elif '亿' in hot_str:
                return int(float(hot_str.replace('亿', '')) * 100000000)
            else:
                return int(hot_str)
        except:
            return 0

    def filter_by_category(self, categories: List[str]) -> List[HotTopic]:
        """按分类筛选热点"""
        return [t for t in self.topics if t.category in categories]

    def filter_by_platform(self, platform: str) -> List[HotTopic]:
        """按平台筛选热点"""
        return [t for t in self.topics if t.platform == platform]

    def get_top_n(self, n: int = 10) -> List[HotTopic]:
        """获取TOP N热点"""
        return self.topics[:n]

    def generate_report(self, top_n: int = 20) -> str:
        """生成热点报告"""
        if not self.topics:
            self.collect_all()

        report = []
        report.append("=" * 60)
        report.append(f"📊 热点选题搜集报告 - {datetime.now().strftime('%Y年%m月%d日 %H:%M')}")
        report.append("=" * 60)
        report.append("")

        # TOP榜单
        report.append(f"## 🔥 全网热点TOP{top_n}")
        report.append("")
        report.append("| 排名 | 热点话题 | 热度 | 平台 | 分类 | 趋势 |")
        report.append("|------|----------|------|------|------|------|")

        for topic in self.topics[:top_n]:
            trend_icon = {"up": "⬆️", "down": "⬇️", "stable": "➡️"}.get(topic.trend, "➡️")
            report.append(f"| {topic.rank} | {topic.title} | {topic.hot_value} | {topic.platform} | {topic.category} | {trend_icon} |")

        report.append("")
        return "\n".join(report)


class WeiboSpider:
    """微博热搜爬虫"""

    def fetch(self) -> List[HotTopic]:
        """
        获取微博热搜榜
        使用微博移动端API（无需登录）
        """
        import requests

        topics = []
        url = "https://weibo.com/ajax/side/hotSearch"

        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X)',
                'Referer': 'https://m.weibo.cn/',
                'Accept': 'application/json',
            }

            response = requests.get(url, headers=headers, timeout=10)
            data = response.json()

            if data.get('ok') == 1:
                realtime = data.get('data', {}).get('realtime', [])

                for i, item in enumerate(realtime[:20]):
                    topics.append(HotTopic(
                        title=item.get('word', ''),
                        rank=i + 1,
                        hot_value=str(item.get('raw_hot', 0)),
                        platform='微博',
                        category=self._classify(item.get('word', '')),
                        trend='up' if item.get('is_boom', 0) else 'stable',
                        url=f"https://s.weibo.com/weibo?q={item.get('word', '')}",
                        tags=self._extract_tags(item.get('word', ''))
                    ))

        except Exception as e:
            logger.error(f"微博热搜抓取失败: {e}")

        return topics

    def _classify(self, title: str) -> str:
        """分类热点"""
        keywords = {
            '科技': ['AI', 'ChatGPT', '手机', '数码', '苹果', '华为', '小米', '芯片', '软件'],
            '娱乐': ['明星', '电影', '综艺', '演唱会', '绯闻', 'CP', '偶像'],
            '社会': ['民生', '政策', '教育', '医疗', '就业', '房价'],
            '体育': ['足球', '篮球', '奥运', '世界杯', '比赛'],
            '财经': ['股市', '基金', '股票', '投资', '理财', '经济'],
            '情感': ['恋爱', '婚姻', '家庭', '亲子', '心理'],
        }

        for category, words in keywords.items():
            if any(w in title for w in words):
                return category
        return '综合'

    def _extract_tags(self, title: str) -> List[str]:
        """提取标签"""
        tags = []
        # 简单实现，实际可用NLP
        if 'AI' in title or 'ChatGPT' in title:
            tags.append('AI')
        if any(w in title for w in ['打工人', '职场', '加班']):
            tags.append('职场')
        return tags


class ZhihuSpider:
    """知乎热榜爬虫"""

    def fetch(self) -> List[HotTopic]:
        """获取知乎热榜"""
        import requests

        topics = []
        url = "https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total"

        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'application/json',
            }

            response = requests.get(url, headers=headers, timeout=10)
            data = response.json()

            if 'data' in data:
                for i, item in enumerate(data['data'][:15]):
                    target = item.get('target', {})
                    topics.append(HotTopic(
                        title=target.get('title', ''),
                        rank=i + 1,
                        hot_value=str(item.get('metrics', {}).get('visit_count', 0)),
                        platform='知乎',
                        category=self._classify(target.get('title', '')),
                        trend='stable',
                        url=target.get('url', '').replace('api', 'www'),
                        tags=[]
                    ))

        except Exception as e:
            logger.error(f"知乎热榜抓取失败: {e}")

        return topics

    def _classify(self, title: str) -> str:
        """分类热点"""
        keywords = {
            '科技': ['AI', '技术', '编程', '代码', '互联网', '软件'],
            '职场': ['工作', '求职', '面试', '职场', '薪资', '晋升'],
            '生活': ['健康', '美食', '旅行', '生活', '日常'],
            '情感': ['恋爱', '关系', '心理', '家庭', '婚姻'],
        }

        for category, words in keywords.items():
            if any(w in title for w in words):
                return category
        return '知识'


class DouyinSpider:
    """抖音热榜爬虫"""

    def fetch(self) -> List[HotTopic]:
        """获取抖音热榜"""
        import requests

        topics = []
        url = "https://www.douyin.com/aweme/v1/hot/search/list/"

        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X)',
                'Referer': 'https://www.douyin.com/',
            }

            response = requests.get(url, headers=headers, timeout=10)
            data = response.json()

            if data.get('status_code') == 0:
                word_list = data.get('data', {}).get('word_list', [])

                for i, item in enumerate(word_list[:15]):
                    topics.append(HotTopic(
                        title=item.get('word', ''),
                        rank=i + 1,
                        hot_value=str(item.get('hot_value', 0)),
                        platform='抖音',
                        category=self._classify(item.get('word', '')),
                        trend='up',
                        url=f"https://www.douyin.com/search/{item.get('word', '')}",
                        tags=[]
                    ))

        except Exception as e:
            logger.error(f"抖音热榜抓取失败: {e}")

        return topics

    def _classify(self, title: str) -> str:
        """分类热点"""
        return '娱乐'


class XiaohongshuSpider:
    """小红书热榜爬虫"""

    def fetch(self) -> List[HotTopic]:
        """获取小红书热榜"""
        import requests

        topics = []
        url = "https://edith.xiaohongshu.com/api/sns/web/v1/search/related_feeds"

        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X)',
                'Referer': 'https://www.xiaohongshu.com/',
            }

            # 小红书API需要签名，实际使用时建议使用第三方库
            logger.warning("小红书API需要登录态，建议手动查看或使用第三方库")

        except Exception as e:
            logger.error(f"小红书热榜抓取失败: {e}")

        return topics

    def _classify(self, title: str) -> str:
        return '种草'


class BaiduSpider:
    """百度指数爬虫"""

    def fetch(self) -> List[HotTopic]:
        """获取百度热搜"""
        import requests

        topics = []
        url = "https://top.baidu.com/api.php"

        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            }

            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code == 200:
                # 百度热搜返回的数据格式需要解析
                logger.info("百度热搜API可能已失效，建议手动查看")

        except Exception as e:
            logger.error(f"百度热搜抓取失败: {e}")

        return topics


class TopicGenerator:
    """选题生成器"""

    def __init__(self, topics: List[HotTopic]):
        self.topics = topics

    def generate_suggestions(self, platform: str = "小红书", count: int = 5) -> List[TopicSuggestion]:
        """为指定平台生成选题建议"""

        suggestions = []

        for topic in self.topics[:count]:
            suggestion = TopicSuggestion(
                topic=topic.title,
                angle=self._generate_angle(topic),
                title=self._generate_title(topic, platform),
                platform=platform,
                content_type=self._get_content_type(topic),
                outline=self._generate_outline(topic, platform),
                tags=self._generate_tags(topic),
                best_time=self._get_best_time(platform),
                breakout_score=self._calculate_score(topic)
            )
            suggestions.append(suggestion)

        return suggestions

    def _generate_angle(self, topic: HotTopic) -> str:
        """生成切入角度"""
        angles = {
            '科技': ['测评体验', '对比分析', '使用教程', '行业解读'],
            '娱乐': ['吃瓜爆料', '深度解析', '个人看法', '粉丝视角'],
            '社会': ['观点输出', '亲身经历', '数据说话', '专家解读'],
            '职场': ['过来人经验', '避坑指南', '实操干货', '心态调整'],
            '情感': ['故事分享', '深度分析', '情感共鸣', '解决方案'],
        }

        category_angles = angles.get(topic.category, ['综合视角', '独特角度', '深度剖析'])
        import random
        return random.choice(category_angles)

    def _generate_title(self, topic: HotTopic, platform: str) -> str:
        """生成爆款标题"""
        templates = {
            '小红书': [
                "救命！这个{topic}真的绝了🔥",
                "没想到{topic}竟然是这样...",
                "姐妹们，{topic}必须知道的事",
                "关于{topic}，我有话要说",
                "盘点{topic}的那些坑",
            ],
            '抖音': [
                "{topic}背后隐藏的真相",
                "为什么{topic}突然火了？",
                "深入了解{topic}",
                "这才是{topic}的正确打开方式",
            ],
            '公众号': [
                "关于{topic}，我想说几句",
                "{topic}：一个值得深思的现象",
                "深度解读{topic}",
                "{topic}为什么值得关注",
            ],
        }

        platform_templates = templates.get(platform, templates['小红书'])
        import random
        template = random.choice(platform_templates)
        return template.format(topic=topic.title)

    def _get_content_type(self, topic: HotTopic) -> str:
        """确定内容类型"""
        type_mapping = {
            '科技': '测评/教程',
            '娱乐': '资讯/观点',
            '社会': '观点/深度',
            '职场': '干货/经验',
            '情感': '故事/共鸣',
        }
        return type_mapping.get(topic.category, '综合内容')

    def _generate_outline(self, topic: HotTopic, platform: str) -> List[str]:
        """生成内容大纲"""
        if platform == '小红书':
            return [
                "📍 开头：引发共鸣的钩子（1-2句）",
                "📍 正文1：话题背景介绍",
                "📍 正文2：核心内容展开（3-5个要点）",
                "📍 正文3：个人见解/观点输出",
                "📍 结尾：互动引导 + 关注引导",
            ]
        else:
            return [
                "📍 开头：热点引入，建立联系",
                "📍 主体：多角度分析热点",
                "📍 结尾：总结观点，引发思考",
            ]

    def _generate_tags(self, topic: HotTopic) -> List[str]:
        """生成推荐标签"""
        tags = [topic.category, '热点', '话题']
        if 'AI' in topic.title:
            tags.append('AI')
        tags.extend(['每日热点', '内容创作', '新媒体运营'])
        return tags

    def _get_best_time(self, platform: str) -> str:
        """获取最佳发布时间"""
        times = {
            '小红书': '12:00-13:00 / 20:00-22:00',
            '抖音': '12:00-14:00 / 18:00-21:00',
            '公众号': '20:00-22:00',
            '微博': '12:00 / 21:00-23:00',
        }
        return times.get(platform, '20:00-22:00')

    def _calculate_score(self, topic: HotTopic) -> float:
        """计算爆款指数"""
        score = 5.0

        # 热度加成
        hot_value = 0
        try:
            hot_value = int(topic.hot_value)
        except:
            pass

        if hot_value > 10000000:
            score += 2.0
        elif hot_value > 1000000:
            score += 1.5
        elif hot_value > 100000:
            score += 1.0

        # 趋势加成
        if topic.trend == 'up':
            score += 1.0

        return min(score, 10.0)


def main():
    """主函数 - 演示用"""
    print("=" * 60)
    print("🔥 热点选题搜集器 v2.0")
    print("=" * 60)
    print()

    # 创建搜集器
    finder = HotTopicFinder()

    # 搜集热点
    print("正在搜集全网热点...")
    topics = finder.collect_all()

    # 生成报告
    report = finder.generate_report(top_n=10)
    print(report)

    # 生成选题建议
    print("\n" + "=" * 60)
    print("💡 选题建议 - 小红书")
    print("=" * 60)

    generator = TopicGenerator(topics)
    suggestions = generator.generate_suggestions(platform='小红书', count=3)

    for i, s in enumerate(suggestions, 1):
        print(f"\n### 选题{i}: {s.title}")
        print(f"- 切入角度: {s.angle}")
        print(f"- 适合平台: {s.platform}")
        print(f"- 内容类型: {s.content_type}")
        print(f"- 爆款指数: {'⭐' * int(s.breakout_score)} ({s.breakout_score}/10)")
        print(f"- 最佳时间: {s.best_time}")
        print(f"- 标签: {' '.join(s.tags)}")


if __name__ == "__main__":
    main()
