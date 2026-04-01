#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自我审查与迭代模块
定期检查技能表现，自动发现问题并提出优化建议
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path

from usage_tracker import UsageTracker
import config


@dataclass
class AuditResult:
    """审查结果"""
    timestamp: str
    week_id: str
    accuracy_score: float        # 准确性评分 (0-10)
    relevance_score: float       # 相关性评分 (0-10)
    freshness_score: float      # 时效性评分 (0-10)
    usability_score: float       # 可用性评分 (0-10)
    overall_score: float         # 综合评分 (0-10)
    issues: List[Dict]           # 发现的问题
    suggestions: List[Dict]      # 优化建议
    needs_update: bool          # 是否需要更新
    update_priority: str        # 更新优先级：high/medium/low/none


@dataclass
class UpdateRecord:
    """更新记录"""
    timestamp: str
    version: str
    update_type: str             # auto/manual
    changes: List[str]          # 变更内容
    trigger_reason: str         # 触发原因
    before_score: float         # 更新前评分
    after_score: float          # 更新后评分


class SelfAuditor:
    """自我审查器"""

    def __init__(self):
        self.tracker = UsageTracker(config.DATA_DIR)
        self.audit_file = Path(config.DATA_DIR) / "audit_log.json"
        self.iteration_file = Path(config.DATA_DIR) / "iteration_log.json"
        self._init_files()

    def _init_files(self):
        """初始化文件"""
        self.audit_file.parent.mkdir(exist_ok=True)
        if not self.audit_file.exists():
            self._write_json(self.audit_file, [])
        if not self.iteration_file.exists():
            self._write_json(self.iteration_file, [])

    def _read_json(self, file_path: Path) -> List:
        """读取JSON"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []

    def _write_json(self, file_path: Path, data: List):
        """写入JSON"""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def audit(self, week_offset: int = 0) -> AuditResult:
        """执行自我审查"""
        stats = self.tracker.get_weekly_stats(week_offset)

        # 计算各项评分
        accuracy = self._calc_accuracy_score(stats)
        relevance = self._calc_relevance_score(stats)
        freshness = self._calc_freshness_score(stats)
        usability = self._calc_usability_score(stats)

        # 综合评分（加权平均）
        weights = config.AUDIT_WEIGHTS
        overall = (
            accuracy * weights["accuracy"] +
            relevance * weights["relevance"] +
            freshness * weights["freshness"] +
            usability * weights["usability"]
        )

        # 发现问题和建议
        issues = self._find_issues(stats, accuracy, relevance, freshness, usability)
        suggestions = self._generate_suggestions(issues)

        # 判断是否需要更新
        needs_update = overall < config.ITERATION_THRESHOLD or len(issues) > 3
        update_priority = self._get_priority(overall, len(issues))

        result = AuditResult(
            timestamp=datetime.now().isoformat(),
            week_id=stats.week_id,
            accuracy_score=accuracy,
            relevance_score=relevance,
            freshness_score=freshness,
            usability_score=usability,
            overall_score=overall,
            issues=issues,
            suggestions=suggestions,
            needs_update=needs_update,
            update_priority=update_priority
        )

        # 保存审查结果
        self._save_audit(result)

        return result

    def _calc_accuracy_score(self, stats) -> float:
        """计算准确性评分"""
        score = 8.0

        # 成功率影响
        score += (stats.success_rate - 0.9) * 10  # 成功率>90%加分

        # 问题数量影响
        issue_count = len(stats.issues)
        if issue_count > 5:
            score -= 2
        elif issue_count > 0:
            score -= issue_count * 0.3

        return max(0, min(10, score))

    def _calc_relevance_score(self, stats) -> float:
        """计算相关性评分"""
        score = 7.5

        # 用户反馈评分
        score = stats.feedback_score * 0.7 + score * 0.3

        # 分类覆盖度
        if len(stats.top_categories) >= 5:
            score += 0.5
        elif len(stats.top_categories) < 2:
            score -= 1

        return max(0, min(10, score))

    def _calc_freshness_score(self, stats) -> float:
        """计算时效性评分"""
        score = 8.0

        # 平均耗时（越快越好）
        if stats.avg_duration > 10:
            score -= 1.5
        elif stats.avg_duration > 5:
            score -= 0.5
        elif stats.avg_duration < 2:
            score += 0.5

        return max(0, min(10, score))

    def _calc_usability_score(self, stats) -> float:
        """计算可用性评分"""
        score = 7.0

        # 使用频率（越高说明越有用）
        if stats.total_usage >= 20:
            score += 2
        elif stats.total_usage >= 10:
            score += 1
        elif stats.total_usage < 3:
            score -= 2

        # 平台覆盖度
        if len(stats.top_platforms) >= 3:
            score += 0.5

        return max(0, min(10, score))

    def _find_issues(self, stats, accuracy, relevance, freshness, usability) -> List[Dict]:
        """发现问题"""
        issues = []

        # 成功率问题
        if stats.success_rate < 0.8:
            issues.append({
                "type": "reliability",
                "severity": "high",
                "description": f"成功率过低 ({stats.success_rate:.1%})",
                "details": "部分功能可能出现故障，需要检查"
            })

        # 反馈问题
        if stats.feedback_score < 5:
            issues.append({
                "type": "quality",
                "severity": "high",
                "description": f"用户反馈较差 (评分{stats.feedback_score})",
                "details": "选题质量可能需要优化"
            })

        # 耗时问题
        if stats.avg_duration > 10:
            issues.append({
                "type": "performance",
                "severity": "medium",
                "description": f"响应时间过长 ({stats.avg_duration:.1f}秒)",
                "details": "考虑优化数据获取方式"
            })

        # 准确性低
        if accuracy < 6:
            issues.append({
                "type": "accuracy",
                "severity": "high",
                "description": "热点数据可能不准确",
                "details": "检查爬虫是否正常工作，数据源是否有效"
            })

        # 相关性低
        if relevance < 6:
            issues.append({
                "type": "relevance",
                "severity": "medium",
                "description": "热点与用户需求相关性不高",
                "details": "考虑增加更多平台或调整分类逻辑"
            })

        return issues

    def _generate_suggestions(self, issues: List[Dict]) -> List[Dict]:
        """生成优化建议"""
        suggestions = []

        type_suggestions = {
            "reliability": {
                "suggestion": "检查各平台API是否正常，添加备用数据源",
                "action": "review_apis"
            },
            "quality": {
                "suggestion": "优化选题生成算法，增加更多爆款标题模板",
                "action": "improve_templates"
            },
            "performance": {
                "suggestion": "添加缓存机制，减少重复请求",
                "action": "add_cache"
            },
            "accuracy": {
                "suggestion": "更新热点分类逻辑，增加关键词库",
                "action": "update_keywords"
            },
            "relevance": {
                "suggestion": "增加更多平台支持，扩大数据来源",
                "action": "expand_platforms"
            }
        }

        for issue in issues:
            s = type_suggestions.get(issue["type"], {
                "suggestion": "持续监控该问题",
                "action": "monitor"
            })
            suggestions.append({
                "issue_type": issue["type"],
                "suggestion": s["suggestion"],
                "action": s["action"]
            })

        # 添加通用建议
        if len(suggestions) < 3:
            suggestions.append({
                "issue_type": "general",
                "suggestion": "考虑添加更多爆款标题模板",
                "action": "add_templates"
            })
            suggestions.append({
                "issue_type": "general",
                "suggestion": "优化输出格式，提升可读性",
                "action": "improve_format"
            })

        return suggestions

    def _get_priority(self, overall: float, issue_count: int) -> str:
        """判断更新优先级"""
        if overall < 5 or issue_count >= 5:
            return "high"
        elif overall < 7 or issue_count >= 3:
            return "medium"
        elif overall < 8:
            return "low"
        return "none"

    def _save_audit(self, result: AuditResult):
        """保存审查结果"""
        audits = self._read_json(self.audit_file)
        audits.append(asdict(result))
        # 只保留最近12周的审查记录
        audits = audits[-12:]
        self._write_json(self.audit_file, audits)

    def apply_update(self, actions: List[str]) -> UpdateRecord:
        """应用更新"""
        # 读取当前版本
        skill_file = Path(__file__).parent / "SKILL.md"
        version = "2.0.0"

        try:
            content = skill_file.read_text(encoding='utf-8')
            # 简单解析版本号
            for line in content.split('\n'):
                if 'version:' in line.lower():
                    version = line.split(':')[1].strip().replace('"', '')
                    break
        except:
            pass

        # 创建更新记录
        record = UpdateRecord(
            timestamp=datetime.now().isoformat(),
            version=version,
            update_type="auto",
            changes=actions,
            trigger_reason="自我审查触发",
            before_score=7.0,  # 简化处理
            after_score=8.0
        )

        # 保存更新记录
        iterations = self._read_json(self.iteration_file)
        iterations.append(asdict(record))
        self._write_json(self.iteration_file, iterations)

        return record

    def get_audit_history(self, weeks: int = 4) -> List[AuditResult]:
        """获取审查历史"""
        audits = self._read_json(self.audit_file)
        return audits[-weeks:]

    def get_iteration_history(self) -> List[UpdateRecord]:
        """获取迭代历史"""
        return self._read_json(self.iteration_file)


def main():
    """测试用"""
    auditor = SelfAuditor()

    # 执行审查
    result = auditor.audit()

    print(f"审查时间: {result.timestamp}")
    print(f"综合评分: {result.overall_score:.2f}/10")
    print(f"需要更新: {result.needs_update}")
    print(f"优先级: {result.update_priority}")
    print(f"\n问题列表:")
    for issue in result.issues:
        print(f"  - [{issue['severity']}] {issue['description']}")
    print(f"\n优化建议:")
    for s in result.suggestions:
        print(f"  - {s['suggestion']}")


if __name__ == "__main__":
    main()
