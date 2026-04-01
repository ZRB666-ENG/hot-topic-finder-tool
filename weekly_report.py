#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
周报生成模块
生成周期性使用报告和迭代建议
"""

from datetime import datetime
from typing import Dict, List, Optional

from usage_tracker import UsageTracker
from self_audit import SelfAuditor
from push_notification import PushNotifier
import config


class WeeklyReportGenerator:
    """周报生成器"""

    def __init__(self):
        self.tracker = UsageTracker(config.DATA_DIR)
        self.auditor = SelfAuditor()
        self.pusher = PushNotifier()

    def generate_report(self, week_offset: int = 0) -> str:
        """生成周报"""
        # 获取统计数据
        current_stats = self.tracker.get_weekly_stats(week_offset)
        previous_stats = self.tracker.get_weekly_stats(week_offset + 1)

        # 执行审查
        audit = self.auditor.audit(week_offset)

        # 获取热门选题
        popular = self.tracker.get_popular_topics(10)

        # 构建报告
        report = self._build_report(current_stats, previous_stats, audit, popular)

        return report

    def _build_report(self, stats, prev_stats, audit, popular) -> str:
        """构建报告内容"""
        report = []

        # 标题
        report.append("# 📊 热点选题搜集器 - 本周报告")
        report.append("")
        report.append(f"**报告周期**: {stats.start_date} ~ {stats.end_date}")
        report.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        report.append("")

        # 概览
        report.append("## 📈 一、概览")
        report.append("")
        report.append("| 指标 | 本周 | 上周 | 变化 |")
        report.append("|------|------|------|------|")

        # 使用次数
        usage_change = self._format_change(stats.total_usage, prev_stats.total_usage)
        report.append(f"| 使用次数 | {stats.total_usage} | {prev_stats.total_usage} | {usage_change} |")

        # 成功率
        rate_change = (stats.success_rate - prev_stats.success_rate) * 100
        report.append(f"| 成功率 | {stats.success_rate:.1%} | {prev_stats.success_rate:.1%} | {rate_change:+.1f}% |")

        # 反馈评分
        fb_change = stats.feedback_score - prev_stats.feedback_score
        report.append(f"| 反馈评分 | {stats.feedback_score:.1f} | {prev_stats.feedback_score:.1f} | {fb_change:+.1f} |")

        # 生成选题数
        topic_change = self._format_change(stats.total_topics_generated, prev_stats.total_topics_generated)
        report.append(f"| 生成选题 | {stats.total_topics_generated} | {prev_stats.total_topics_generated} | {topic_change} |")

        report.append("")

        # 平台分析
        report.append("## 🏆 二、平台使用分析")
        report.append("")
        if stats.top_platforms:
            sorted_platforms = sorted(stats.top_platforms.items(), key=lambda x: x[1], reverse=True)
            for platform, count in sorted_platforms[:5]:
                pct = count / stats.total_usage * 100 if stats.total_usage > 0 else 0
                bar = "█" * int(pct / 5)
                report.append(f"| {platform} | {bar} {pct:.0f}% | {count}次 |")
        else:
            report.append("*暂无数据*")
        report.append("")

        # 分类分析
        report.append("## 📂 三、话题分类分布")
        report.append("")
        if stats.top_categories:
            sorted_cats = sorted(stats.top_categories.items(), key=lambda x: x[1], reverse=True)
            for cat, count in sorted_cats[:5]:
                pct = count / sum(stats.top_categories.values()) * 100
                report.append(f"- **{cat}**: {count}次 ({pct:.0f}%)")
        else:
            report.append("*暂无数据*")
        report.append("")

        # 热门选题
        if popular:
            report.append("## 🔥 四、最受欢迎的热点选题")
            report.append("")
            for i, item in enumerate(popular[:5], 1):
                report.append(f"{i}. {item['topic']} ({item['count']}次选用)")
            report.append("")

        # 健康度评估
        report.append("## 💚 五、技能健康度评估")
        report.append("")
        report.append(f"**综合评分**: {audit.overall_score:.1f}/10 {'✅' if audit.overall_score >= 7 else '⚠️'}")
        report.append("")
        report.append("| 维度 | 评分 | 状态 |")
        report.append("|------|------|------|")
        report.append(f"| 准确性 | {audit.accuracy_score:.1f} | {'✅' if audit.accuracy_score >= 7 else '⚠️'} |")
        report.append(f"| 相关性 | {audit.relevance_score:.1f} | {'✅' if audit.relevance_score >= 7 else '⚠️'} |")
        report.append(f"| 时效性 | {audit.freshness_score:.1f} | {'✅' if audit.freshness_score >= 7 else '⚠️'} |")
        report.append(f"| 可用性 | {audit.usability_score:.1f} | {'✅' if audit.usability_score >= 7 else '⚠️'} |")
        report.append("")

        # 发现的问题
        if audit.issues:
            report.append("## ⚠️ 六、发现问题")
            report.append("")
            for issue in audit.issues:
                emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(issue["severity"], "⚪")
                report.append(f"{emoji} **{issue['description']}**")
                report.append(f"   > {issue['details']}")
            report.append("")

        # 优化建议
        if audit.suggestions:
            report.append("## 💡 七、优化建议")
            report.append("")
            for i, s in enumerate(audit.suggestions[:5], 1):
                report.append(f"{i}. {s['suggestion']}")
            report.append("")

        # 更新计划
        if audit.needs_update:
            report.append("## 🔄 八、本周更新计划")
            report.append("")
            report.append(f"**优先级**: {audit.update_priority.upper()}")
            report.append("")
            report.append("根据本周审查结果，将进行以下优化：")
            for action in set(s["action"] for s in audit.suggestions):
                report.append(f"- ☐ {self._action_to_text(action)}")

        report.append("")
        report.append("---")
        report.append("*由热点选题搜集器自动生成*")

        return "\n".join(report)

    def _format_change(self, current: int, previous: int) -> str:
        """格式化变化"""
        if previous == 0:
            return "🆕 新" if current > 0 else "-"
        diff = current - previous
        pct = diff / previous * 100
        if diff > 0:
            return f"📈 {pct:+.0f}%"
        elif diff < 0:
            return f"📉 {pct:+.0f}%"
        return "-"

    def _action_to_text(self, action: str) -> str:
        """动作转文字"""
        action_map = {
            "review_apis": "检查并优化各平台数据接口",
            "improve_templates": "增加更多爆款标题模板",
            "add_cache": "添加数据缓存机制",
            "update_keywords": "更新热点关键词库",
            "expand_platforms": "扩展更多平台数据源",
            "add_templates": "添加新的内容模板",
            "improve_format": "优化输出格式",
            "monitor": "持续监控相关指标"
        }
        return action_map.get(action, action)

    def send_report(self, week_offset: int = 0) -> dict:
        """生成并发送周报"""
        report = self.generate_report(week_offset)
        return self.pusher.send_weekly_report(report)


def main():
    """测试用"""
    generator = WeeklyReportGenerator()

    # 生成报告（仅本地）
    report = generator.generate_report()
    print(report)


if __name__ == "__main__":
    main()
