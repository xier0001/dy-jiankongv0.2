"""外部观察直播间：竞品观察分析器。

适用前提：没有订单和支付数据，只能基于公开数据进行观察和推测。
禁止输出真实下单人数、支付人数、成交金额、GMV。
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from packages.common.types import (
    MonitoringLevel,
    AnalysisMode,
    DataSourceType,
    SourceConfidence,
)


class ExternalObservationAnalyzer:
    """外部竞品观察分析器。仅外部观察模式可用。"""

    # 报告中禁止出现的字段
    FORBIDDEN_FIELDS = frozenset({
        "order_count",
        "payment_count",
        "payment_order_count",
        "payment_amount",
        "gmv",
        "refund_count",
        "refund_amount",
        "conversion_rate",
        "real_buyer_profile",
    })

    def __init__(
        self,
        monitoring_level: MonitoringLevel,
        analysis_mode: AnalysisMode,
    ):
        if analysis_mode != AnalysisMode.EXTERNAL_OBSERVATION:
            raise ValueError(
                f"ExternalObservationAnalyzer 仅支持 external_observation 模式，"
                f"当前模式: {analysis_mode.value}"
            )
        self.monitoring_level = monitoring_level
        self.analysis_mode = analysis_mode

    def analyze_public_metrics(
        self,
        viewer_trend: str = "stable",
        comment_activity: str = "normal",
        host_emphasis: list[str] | None = None,
        keywords: dict[str, list[str]] | None = None,
    ) -> dict[str, Any]:
        """分析公开指标。

        Args:
            viewer_trend: 在线趋势 (rising/stable/falling)
            comment_activity: 评论活跃度 (high/normal/low)
            host_emphasis: 主播正在强调的内容
            keywords: 关键词分类 {"high_intent": [...], "blocker": [...]}

        Returns:
            公开观察结果
        """
        keywords = keywords or {}
        host_emphasis = host_emphasis or []

        # 判断购买意向趋势
        intent_signal = "neutral"
        high_intent = keywords.get("high_intent", [])
        blockers = keywords.get("blocker", [])

        if len(high_intent) > len(blockers) and viewer_trend == "rising":
            intent_signal = "possibly_rising"
        elif len(blockers) > len(high_intent):
            intent_signal = "possibly_falling"

        return {
            "observation_type": "public_metrics",
            "viewer_trend": viewer_trend,
            "comment_activity": comment_activity,
            "host_emphasis": host_emphasis,
            "high_intent_keywords": high_intent,
            "blocker_keywords": blockers,
            "intent_signal": intent_signal,
            "source_type": DataSourceType.PUBLIC_OBSERVATION.value,
            "source_confidence": SourceConfidence.MEDIUM.value,
            "permission_level": self.monitoring_level.value,
            "analysis_mode": self.analysis_mode.value,
        }

    def generate_report(
        self,
        observations: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """生成竞品观察报告。

        注意：报告中不得出现真实经营指标。
        """
        # 校验所有观察数据
        for obs in observations:
            violations = [
                f for f in obs if f in self.FORBIDDEN_FIELDS
            ]
            if violations:
                raise ValueError(
                    f"外部观察数据包含禁止字段: {violations}"
                )

        # 汇总趋势
        trends = [obs.get("viewer_trend", "stable") for obs in observations]
        rising_count = trends.count("rising")
        trend_summary = "上升" if rising_count > len(trends) / 2 else "平稳"

        # 汇总高意向关键词
        all_high_intent = []
        for obs in observations:
            all_high_intent.extend(obs.get("high_intent_keywords", []))
        unique_high_intent = list(set(all_high_intent))

        return {
            "report_type": "external_observation",
            "monitoring_level": self.monitoring_level.value,
            "analysis_mode": self.analysis_mode.value,
            "observation_count": len(observations),
            "trend_summary": trend_summary,
            "high_intent_keywords": unique_high_intent,
            "observations": observations,
            "source_type": DataSourceType.PUBLIC_OBSERVATION.value,
            "source_confidence": SourceConfidence.MEDIUM.value,
            "disclaimer": (
                "本报告基于公开观察数据，包含购买意向推测和话术效果推测，"
                "不代表真实成交情况。"
            ),
            "forbidden_note": (
                "本报告不包含真实下单人数、支付人数、成交金额、GMV。"
            ),
        }
