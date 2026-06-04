"""External observation: competitive report generator."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from packages.common.types import DataSourceType, SourceConfidence
from packages.common.policy import PermissionPolicy


class ExternalReporter:
    """Competitive observation quick report generator."""

    DISCLAIMER = "This report is based on public observation data, including purchase intent speculation and speech effect speculation, and does not represent real transaction data."

    def generate_quick_report(
        self,
        room_name: str,
        collector_result: dict[str, Any],
        keyword_analysis: dict[str, Any],
        purchase_intent: dict[str, Any],
    ) -> dict[str, Any]:
        report = {
            "report_type": "external_observation_quick",
            "room_name": room_name,
            "generated_at": datetime.utcnow().isoformat(),
            "disclaimer": self.DISCLAIMER,
            "public_performance": {
                "is_live": collector_result.get("is_live", False),
                "viewer_count": collector_result.get("viewer_count"),
                "viewer_trend": self._judge_trend(
                    collector_result.get("viewer_count"),
                    collector_result.get("prev_viewer_count"),
                ),
                "like_count": collector_result.get("like_count"),
                "share_count": collector_result.get("share_count"),
                "follow_count": collector_result.get("follow_count"),
            },
            "comment_analysis": {
                "total_comments": keyword_analysis.get("total_comments", 0),
                "high_intent_count": keyword_analysis.get("high_intent_count", 0),
                "high_intent_ratio": keyword_analysis.get("high_intent_ratio", 0),
                "top_intent_keywords": [
                    kw for kw, _ in keyword_analysis.get("top_intent_keywords", [])[:5]
                ],
                "top_blocker_keywords": [
                    kw for kw, _ in keyword_analysis.get("top_blocker_keywords", [])[:5]
                ],
            },
            "purchase_intent": {
                "intent_score": purchase_intent.get("avg_intent_score", 0),
                "intent_judgment": self._judge_intent(
                    purchase_intent.get("avg_intent_score", 0)
                ),
                "driver_keywords": purchase_intent.get("top_driver_keywords", []),
            },
            "host_speech": self._extract_speech_summary(
                collector_result.get("host_speech_nodes", [])
            ),
            "source_type": DataSourceType.PUBLIC_OBSERVATION.value,
            "source_confidence": SourceConfidence.MEDIUM.value,
            "permission_level": "L0",
        }

        policy = PermissionPolicy.safe_for_external()
        report = policy.filter_report_fields(report)
        return report

    def format_text_report(self, report: dict[str, Any]) -> str:
        pa = report.get("public_performance", {})
        ca = report.get("comment_analysis", {})
        pi = report.get("purchase_intent", {})
        hs = report.get("host_speech", {})

        lines = [
            "[Competitive Live Observation | %s]" % report.get("generated_at", "")[:16],
            "Room: %s (External Observation)" % report.get("room_name", "Unknown"),
            "Data confidence: public_observation / medium",
            "",
            "[Public Performance]",
            "  Viewer trend: %s" % pa.get("viewer_trend", "unknown"),
            "  Current viewers: %s" % pa.get("viewer_count", "unknown"),
            "  Likes: %s" % pa.get("like_count", "unknown"),
            "  Shares: %s" % pa.get("share_count", "unknown"),
            "  New follows: %s" % pa.get("follow_count", "unknown"),
            "",
            "[Comment Analysis]",
            "  Total comments: %d" % ca.get("total_comments", 0),
            "  High-intent: %d (%.1f%%)" % (
                ca.get("high_intent_count", 0),
                ca.get("high_intent_ratio", 0) * 100,
            ),
            "  Intent keywords: %s" % ", ".join(ca.get("top_intent_keywords", [])),
            "  Blocker keywords: %s" % ", ".join(ca.get("top_blocker_keywords", [])),
            "",
            "[Purchase Intent]",
            "  Intent score: %.2f" % pi.get("intent_score", 0),
            "  Judgment: %s" % pi.get("intent_judgment", "unknown"),
            "  Driver keywords: %s" % ", ".join(pi.get("driver_keywords", [])),
            "",
            "[Host Speech]",
            "  Price anchor: %d" % hs.get("price_anchor_count", 0),
            "  Urgency: %d" % hs.get("urgency_count", 0),
            "  Order guide: %d" % hs.get("order_guide_count", 0),
            "",
            self.DISCLAIMER,
        ]
        return "\n".join(lines)

    @staticmethod
    def _judge_trend(current, previous):
        if current is None:
            return "unknown"
        if previous is None:
            return "first_observation"
        if current > previous * 1.1:
            return "rising"
        elif current < previous * 0.9:
            return "falling"
        return "stable"

    @staticmethod
    def _judge_intent(score):
        if score >= 0.7:
            return "Purchase intent may be significantly rising"
        elif score >= 0.4:
            return "Purchase intent may be rising"
        elif score >= 0.2:
            return "Purchase intent is stable"
        return "Purchase intent may be low"

    @staticmethod
    def _extract_speech_summary(nodes):
        summary = {
            "price_anchor_count": 0,
            "urgency_count": 0,
            "order_guide_count": 0,
            "benefit_count": 0,
            "faq_count": 0,
        }
        for node in nodes:
            ntype = node.get("type", "")
            if ntype == "price_anchor":
                summary["price_anchor_count"] += 1
            elif ntype == "urgency":
                summary["urgency_count"] += 1
            elif ntype == "order_guide":
                summary["order_guide_count"] += 1
            elif ntype == "benefit":
                summary["benefit_count"] += 1
            elif ntype == "faq":
                summary["faq_count"] += 1
        return summary
