#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
热点选题搜集器 - 主入口
支持多种运行模式：
- hot: 搜集热点
- report: 生成周报
- audit: 执行审查
- iterate: 执行迭代
- all: 执行全部（周日7点调用）
"""

import sys
import argparse
from datetime import datetime

# 添加当前目录到路径
sys.path.insert(0, '.')

from hot_topic_finder import HotTopicFinder, TopicGenerator
from weekly_report import WeeklyReportGenerator
from self_audit import SelfAuditor
from push_notification import PushNotifier
import config


def run_hot_search():
    """运行热点搜集"""
    print("=" * 60)
    print("🔥 热点搜集模式")
    print("=" * 60)

    finder = HotTopicFinder()
    topics = finder.collect_all()

    if topics:
        print(f"\n✅ 成功获取 {len(topics)} 条热点")
        print("\nTOP10 热点:")
        print(finder.generate_report(top_n=10))

        # 生成选题建议
        generator = TopicGenerator(topics)
        suggestions = generator.generate_suggestions(platform='小红书', count=3)

        print("\n" + "=" * 60)
        print("💡 小红书选题建议")
        print("=" * 60)
        for i, s in enumerate(suggestions, 1):
            print(f"\n📝 选题{i}: {s.title}")
            print(f"   角度: {s.angle}")
            print(f"   爆款指数: {'⭐' * int(s.breakout_score)} ({s.breakout_score}/10)")
            print(f"   时间: {s.best_time}")

        return True
    else:
        print("❌ 获取热点失败")
        return False


def run_weekly_report():
    """运行周报"""
    print("=" * 60)
    print("📊 周报模式")
    print("=" * 60)

    generator = WeeklyReportGenerator()
    report = generator.generate_report()

    print(report)

    # 推送到微信
    print("\n正在推送到微信...")
    result = generator.send_report()

    if result.get("code") == 0:
        print("✅ 周报已推送成功！")
    else:
        print(f"❌ 推送失败: {result.get('message')}")

    return True


def run_audit():
    """运行自我审查"""
    print("=" * 60)
    print("🔍 自我审查模式")
    print("=" * 60)

    auditor = SelfAuditor()
    result = auditor.audit()

    print(f"\n审查时间: {result.timestamp}")
    print(f"综合评分: {result.overall_score:.2f}/10 {'✅' if result.overall_score >= 7 else '⚠️'}")
    print(f"需要更新: {'是' if result.needs_update else '否'}")
    print(f"优先级: {result.update_priority.upper()}")

    if result.issues:
        print("\n发现的问题:")
        for issue in result.issues:
            emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(issue["severity"], "⚪")
            print(f"  {emoji} [{issue['severity'].upper()}] {issue['description']}")

    if result.suggestions:
        print("\n优化建议:")
        for s in result.suggestions:
            print(f"  • {s['suggestion']}")

    return True


def run_iteration():
    """运行迭代更新"""
    print("=" * 60)
    print("🔄 迭代更新模式")
    print("=" * 60)

    auditor = SelfAuditor()
    pusher = PushNotifier()

    # 执行审查
    audit = auditor.audit()

    if not audit.needs_update:
        print("\n✅ 技能表现良好，无需更新")
        return True

    # 生成更新内容
    changes = [s["action"] for s in audit.suggestions]

    print(f"\n将执行以下更新:")
    for c in changes:
        print(f"  • {auditor._action_to_text(c)}")

    # 应用更新
    record = auditor.apply_update(changes)

    print(f"\n✅ 更新已记录")
    print(f"版本: {record.version}")
    print(f"变更: {len(record.changes)}项")

    # 发送通知
    notice = f"""
# 🔄 迭代更新通知

**时间**: {datetime.now().strftime('%Y-%m-%d %H:%M')}

**更新原因**: {'自动审查触发' if audit.needs_update else '手动触发'}

**更新内容**:
"""
    for c in changes:
        notice += f"- {auditor._action_to_text(c)}\n"

    notice += f"""
**效果预估**:
- 更新前评分: {record.before_score:.1f}
- 更新后评分: {record.after_score:.1f}

---
*由热点选题搜集器自动执行*
"""

    result = pusher.send_iteration_notice(notice)

    if result.get("code") == 0:
        print("✅ 更新通知已推送")
    else:
        print(f"⚠️ 推送失败: {result.get('message')}")

    return True


def run_all():
    """运行完整流程（周日7点调用）"""
    print("=" * 60)
    print("🚀 完整流程模式")
    print("=" * 60)

    # 1. 自我审查
    print("\n[1/4] 执行自我审查...")
    run_audit()

    # 2. 如需更新则执行迭代
    print("\n[2/4] 检查并执行迭代...")
    auditor = SelfAuditor()
    audit = auditor.audit()
    if audit.needs_update:
        run_iteration()
    else:
        print("✅ 无需迭代更新")

    # 3. 搜集热点
    print("\n[3/4] 搜集最新热点...")
    run_hot_search()

    # 4. 生成并发送周报
    print("\n[4/4] 生成并发送周报...")
    run_weekly_report()

    print("\n" + "=" * 60)
    print("✅ 完整流程执行完毕")
    print("=" * 60)

    return True


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='热点选题搜集器')
    parser.add_argument('mode', nargs='?', default='hot',
                        choices=['hot', 'report', 'audit', 'iterate', 'all'],
                        help='运行模式')
    parser.add_argument('--push', action='store_true', help='启用推送')

    args = parser.parse_args()

    # 配置推送
    if args.push:
        config.ENABLE_PUSH = True

    # 根据模式执行
    modes = {
        'hot': run_hot_search,
        'report': run_weekly_report,
        'audit': run_audit,
        'iterate': run_iteration,
        'all': run_all
    }

    success = modes[args.mode]()

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
