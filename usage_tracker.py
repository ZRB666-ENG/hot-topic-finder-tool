#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用数据追踪模块
记录用户使用行为，用于后续分析和迭代优化
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict, field
from pathlib import Path


@dataclass
class UsageRecord:
    """单次使用记录"""
    timestamp: str                    # 时间戳
    action: str                       # 动作类型：search/collect/generate/report
    platform: str                     # 目标平台
    category: str                     # 话题分类
    topic_count: int                  # 生成立题数量
    duration: float                   # 耗时（秒）
    success: bool                    # 是否成功
    error_msg: str = ""               # 错误信息
    user_feedback: str = ""           # 用户反馈：good/bad/normal
    topics_selected: List[str] = field(default_factory=list)  # 用户选择的热点


@dataclass
class WeeklyStats:
    """周统计数据"""
    week_id: str                      # 周ID (如 2026-W14)
    start_date: str                   # 周开始日期
    end_date: str                     # 周结束日期
    total_usage: int                  # 总使用次数
    total_searches: int               # 总搜索次数
    total_topics_generated: int       # 总生成选题数
    avg_duration: float               # 平均耗时
    success_rate: float               # 成功率
    top_platforms: Dict[str, int]    # 各平台使用频次
    top_categories: Dict[str, int]   # 各分类使用频次
    feedback_score: float            # 用户反馈评分 (0-10)
    issues: List[str]                 # 出现的问题列表


class UsageTracker:
    """使用数据追踪器"""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)

        self.usage_file = self.data_dir / "usage_log.json"
        self.feedback_file = self.data_dir / "feedback_log.json"
        self.audit_file = self.data_dir / "audit_log.json"

        self._init_files()

    def _init_files(self):
        """初始化数据文件"""
        if not self.usage_file.exists():
            self._write_json(self.usage_file, [])
        if not self.feedback_file.exists():
            self._write_json(self.feedback_file, [])
        if not self.audit_file.exists():
            self._write_json(self.audit_file, [])

    def _read_json(self, file_path: Path) -> Any:
        """读取JSON文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []

    def _write_json(self, file_path: Path, data: Any):
        """写入JSON文件"""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def log_usage(self,
                  action: str,
                  platform: str = "",
                  category: str = "",
                  topic_count: int = 0,
                  duration: float = 0,
                  success: bool = True,
                  error_msg: str = "",
                  topics_selected: List[str] = None):
        """记录一次使用"""
        record = UsageRecord(
            timestamp=datetime.now().isoformat(),
            action=action,
            platform=platform,
            category=category,
            topic_count=topic_count,
            duration=duration,
            success=success,
            error_msg=error_msg,
            topics_selected=topics_selected or []
        )

        usage_list = self._read_json(self.usage_file)
        usage_list.append(asdict(record))
        self._write_json(self.usage_file, usage_list)

        return record

    def log_feedback(self, feedback: str, details: str = ""):
        """记录用户反馈"""
        feedback_record = {
            "timestamp": datetime.now().isoformat(),
            "feedback": feedback,  # good/bad/normal
            "details": details
        }

        feedback_list = self._read_json(self.feedback_file)
        feedback_list.append(feedback_record)
        self._write_json(self.feedback_file, feedback_list)

    def get_weekly_stats(self, week_offset: int = 0) -> WeeklyStats:
        """获取指定周的统计数据"""
        from datetime import timedelta

        today = datetime.now()
        # 计算目标周的周一
        days_since_monday = today.weekday()
        this_monday = today - timedelta(days=days_since_monday + week_offset * 7)

        week_start = this_monday.replace(hour=0, minute=0, second=0, microsecond=0)
        week_end = week_start + timedelta(days=6, hours=23, minutes=59, seconds=59)

        week_id = week_start.strftime("%Y-W%W")

        # 筛选本周数据
        usage_list = self._read_json(self.usage_file)
        week_usage = [
            r for r in usage_list
            if week_start.isoformat() <= r["timestamp"] <= week_end.isoformat()
        ]

        # 统计
        total_usage = len(week_usage)
        total_searches = sum(1 for r in week_usage if r["action"] == "search")
        total_topics = sum(r.get("topic_count", 0) for r in week_usage)

        durations = [r["duration"] for r in week_usage if r["duration"] > 0]
        avg_duration = sum(durations) / len(durations) if durations else 0

        successes = sum(1 for r in week_usage if r["success"])
        success_rate = successes / total_usage if total_usage > 0 else 0

        # 平台和分类统计
        top_platforms = {}
        top_categories = {}
        for r in week_usage:
            p = r.get("platform", "未知")
            top_platforms[p] = top_platforms.get(p, 0) + 1
            c = r.get("category", "未知")
            top_categories[c] = top_categories.get(c, 0) + 1

        # 用户反馈统计
        feedback_list = self._read_json(self.feedback_file)
        week_feedback = [
            f for f in feedback_list
            if week_start.isoformat() <= f["timestamp"] <= week_end.isoformat()
        ]

        feedback_score = self._calc_feedback_score(week_feedback)

        # 问题列表
        issues = [r["error_msg"] for r in week_usage if r.get("error_msg")]

        return WeeklyStats(
            week_id=week_id,
            start_date=week_start.strftime("%Y-%m-%d"),
            end_date=week_end.strftime("%Y-%m-%d"),
            total_usage=total_usage,
            total_searches=total_searches,
            total_topics_generated=total_topics,
            avg_duration=avg_duration,
            success_rate=success_rate,
            top_platforms=top_platforms,
            top_categories=top_categories,
            feedback_score=feedback_score,
            issues=issues[:10]  # 最多10条
        )

    def _calc_feedback_score(self, feedback_list: List) -> float:
        """计算反馈评分"""
        if not feedback_list:
            return 5.0  # 默认5分

        score_map = {"good": 10, "normal": 5, "bad": 0}
        scores = [score_map.get(f.get("feedback", "normal"), 5) for f in feedback_list]
        return sum(scores) / len(scores) if scores else 5.0

    def get_all_weekly_stats(self, weeks: int = 4) -> List[WeeklyStats]:
        """获取最近N周的统计数据"""
        return [self.get_weekly_stats(-i) for i in range(weeks)]

    def get_popular_topics(self, limit: int = 10) -> List[Dict]:
        """获取最受欢迎的热点话题"""
        usage_list = self._read_json(self.usage_file)

        topic_counts = {}
        for r in usage_list:
            for topic in r.get("topics_selected", []):
                topic_counts[topic] = topic_counts.get(topic, 0) + 1

        sorted_topics = sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)
        return [{"topic": t, "count": c} for t, c in sorted_topics[:limit]]

    def clear_old_data(self, days: int = 90):
        """清理旧数据（保留最近N天）"""
        from datetime import timedelta

        cutoff = (datetime.now() - timedelta(days=days)).isoformat()

        # 清理使用记录
        usage_list = self._read_json(self.usage_file)
        usage_list = [r for r in usage_list if r["timestamp"] >= cutoff]
        self._write_json(self.usage_file, usage_list)

        # 清理反馈记录
        feedback_list = self._read_json(self.feedback_file)
        feedback_list = [f for f in feedback_list if f["timestamp"] >= cutoff]
        self._write_json(self.feedback_file, feedback_list)


def main():
    """测试用"""
    tracker = UsageTracker()

    # 模拟记录
    tracker.log_usage(
        action="search",
        platform="微博",
        category="科技",
        topic_count=5,
        duration=2.5,
        success=True
    )

    tracker.log_feedback("good", "热点很准")

    # 获取本周统计
    stats = tracker.get_weekly_stats()
    print(f"本周使用次数: {stats.total_usage}")
    print(f"成功率: {stats.success_rate:.1%}")
    print(f"反馈评分: {stats.feedback_score}")


if __name__ == "__main__":
    main()
