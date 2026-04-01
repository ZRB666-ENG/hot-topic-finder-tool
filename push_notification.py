#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
推送通知模块
通过Server酱推送到微信
"""

import requests
from typing import Optional
from datetime import datetime

import config


class PushNotifier:
    """微信推送通知器"""

    def __init__(self, sendkey: Optional[str] = None):
        self.sendkey = sendkey or config.SERVERCHAN_SENDKEY
        self.api_url = f"https://sct.ftqq.com/{self.sendkey}.send"

    def send(self,
             title: str,
             content: str,
             short: bool = False) -> dict:
        """
        发送推送

        Args:
            title: 标题（最长64字符）
            content: 内容（支持Markdown）
            short: 是否使用Turbo通道（更快但有频率限制）

        Returns:
            dict: 推送结果
        """
        if not config.ENABLE_PUSH:
            print("[推送已禁用] 内容预览:")
            print(f"标题: {title}")
            print(f"内容: {content[:200]}...")
            return {"code": 0, "message": "推送已禁用"}

        if self.sendkey == "your_sendkey_here":
            print("[未配置SendKey] 请先在 config.py 中设置 SERVERCHAN_SENDKEY")
            return {"code": -1, "message": "SendKey未配置"}

        # 构建请求
        data = {
            "title": title[:64],  # 标题最长64字符
            "desp": content,
            "short": "true" if short else "false"
        }

        try:
            response = requests.post(self.api_url, data=data, timeout=10)
            result = response.json()

            if result.get("code") == 0:
                print(f"[推送成功] {title}")
            else:
                print(f"[推送失败] {result.get("message", "未知错误")}")

            return result

        except requests.exceptions.Timeout:
            print("[推送超时] 网络连接失败")
            return {"code": -2, "message": "请求超时"}
        except Exception as e:
            print(f"[推送异常] {str(e)}")
            return {"code": -3, "message": str(e)}

    def send_weekly_report(self, report_content: str) -> dict:
        """发送周报"""
        title = f"📊 热点选题搜集器周报 - {datetime.now().strftime('%m/%d')}"
        return self.send(title, report_content)

    def send_iteration_notice(self, content: str) -> dict:
        """发送迭代更新通知"""
        title = f"🔄 热点选题搜集器更新 - {datetime.now().strftime('%m/%d')}"
        return self.send(title, content)

    def send_error_alert(self, error_msg: str) -> dict:
        """发送错误警报"""
        title = f"⚠️ 热点选题搜集器异常 - {datetime.now().strftime('%m/%d %H:%M')}"
        return self.send(title, f"**错误信息**\n\n{error_msg}", short=True)


def main():
    """测试用"""
    pusher = PushNotifier()

    # 测试推送
    test_content = """
# 测试推送

这是一条测试消息，确认推送功能正常工作。

**时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

如果收到此消息，说明配置正确！
"""

    # 取消注释以下行进行测试
    # pusher.send("测试消息", test_content)


if __name__ == "__main__":
    main()
