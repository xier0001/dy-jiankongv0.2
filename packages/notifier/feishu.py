"""Feishu notifier: send summaries and alerts."""

from __future__ import annotations

from typing import Any
from packages.common.policy import PermissionPolicy


class FeishuNotifier:
    """Feishu notifier. Only sends summaries and alerts, never raw data."""

    def __init__(self, webhook_url: str | None = None):
        self.webhook_url = webhook_url

    def send_report(self, report_text: str, report_data: dict[str, Any]) -> bool:
        sanitized = PermissionPolicy.sanitize_for_feishu(report_data)
        if self.webhook_url:
            return self._send_webhook(report_text)
        else:
            print(report_text)
            return True

    def send_alert(self, alert_type: str, message: str, data: dict[str, Any] | None = None) -> bool:
        sanitized = PermissionPolicy.sanitize_for_feishu(data or {})
        alert_text = "[ALERT] %s: %s" % (alert_type, message)
        if self.webhook_url:
            return self._send_webhook(alert_text)
        else:
            print(alert_text)
            return True

    def _send_webhook(self, text: str) -> bool:
        try:
            import requests
            resp = requests.post(
                self.webhook_url,
                json={"msg_type": "text", "content": {"text": text}},
                timeout=10,
            )
            return resp.status_code == 200
        except ImportError:
            print("[WARN] requests not installed")
            return False
        except Exception as e:
            print("[ERROR] Feishu send failed: %s" % e)
            return False
