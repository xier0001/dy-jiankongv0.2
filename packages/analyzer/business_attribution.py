"""自有/授权直播间：销售转化归因分析器。

适用前提：必须有订单、支付、商品点击或官方/商家侧经营数据。
输出时应表述为"相关性较强的转化窗口"，不要写成绝对因果。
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


class BusinessAttributionAnalyzer:
    """销售转化归因分析器。仅自有/授权模式可用。"""

    # 归因权重（MVP 可解释版本）
    WEIGHTS = {
        "high_intent_comment_growth": 0.25,
        "viewer_growth": 0.20,
        "product_click_growth": 0.20,
        "payment_growth": 0.25,
        "negative_comment_growth": -0.10,
    }

    def __init__(
        self,
        monitoring_level: MonitoringLevel,
        analysis_mode: AnalysisMode,
    ):
        if analysis_mode != AnalysisMode.BUSINESS_ATTRIBUTION:
            raise ValueError(
                f"BusinessAttributionAnalyzer 仅支持 business_attribution 模式，"
                f"当前模式: {analysis_mode.value}"
            )
        if monitoring_level not in (MonitoringLevel.L2, MonitoringLevel.L3):
            raise ValueError(
                f"BusinessAttributionAnalyzer 仅支持 L2/L3 权限等级，"
                f"当前等级: {monitoring_level.value}"
            )
        self.monitoring_level = monitoring_level
        self.analysis_mode = analysis_mode

    def calculate_attribution_score(
        self,
        high_intent_comment_growth: float = 0.0,
        viewer_growth: float = 0.0,
        product_click_growth: float = 0.0,
        payment_growth: float = 0.0,
        negative_comment_growth: float = 0.0,
    ) -> float:
        """计算归因得分。"""
        score = (
            self.WEIGHTS["high_intent_comment_growth"] * high_intent_comment_growth
            + self.WEIGHTS["viewer_growth"] * viewer_growth
            + self.WEIGHTS["product_click_growth"] * product_click_growth
            + self.WEIGHTS["payment_growth"] * payment_growth
            + self.WEIGHTS["negative_comment_growth"] * negative_comment_growth
        )
        return max(0.0, min(1.0, score))

    def analyze_window(
        self,
        window_start: datetime,
        window_end: datetime,
        metrics: dict[str, float],
    ) -> dict[str, Any]:
        """分析单个时间窗口的转化归因。

        Args:
            metrics: 包含 high_intent_comment_growth, viewer_growth,
                     product_click_growth, payment_growth,
                     negative_comment_growth

        Returns:
            归因结果字典，包含 attribution_score, main_drivers,
            main_blockers, evidence_metrics, report_statement
        """
        score = self.calculate_attribution_score(**{
            k: metrics.get(k, 0.0) for k in self.WEIGHTS
        })

        # 识别主要驱动因素
        drivers = []
        for key, weight in self.WEIGHTS.items():
            if weight > 0 and metrics.get(key, 0) > 0.1:
                drivers.append({
                    "factor": key,
                    "weight": weight,
                    "value": metrics.get(key, 0),
                })
        drivers.sort(key=lambda x: x["weight"] * x["value"], reverse=True)

        # 识别主要阻塞因素
        blockers = []
        if metrics.get("negative_comment_growth", 0) > 0.1:
            blockers.append({
                "factor": "negative_comment_growth",
                "value": metrics.get("negative_comment_growth", 0),
            })

        return {
            "window_start": window_start.isoformat(),
            "window_end": window_end.isoformat(),
            "attribution_score": round(score, 4),
            "main_drivers": drivers,
            "main_blockers": blockers,
            "evidence_metrics": metrics,
            "source_type": DataSourceType.ESTIMATED.value,
            "source_confidence": SourceConfidence.MEDIUM.value,
            "permission_level": self.monitoring_level.value,
            "analysis_mode": self.analysis_mode.value,
            "report_statement": (
                f"本窗口与转化提升相关性较强（得分 {score:.2f}），"
                f"主要由 {', '.join(d['factor'] for d in drivers[:3])} 驱动。"
                f"注意：此为相关性分析，非绝对因果。"
            ),
        }

    def generate_report(
        self,
        session_metrics: dict[str, Any],
        windows: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """生成经营归因报告。"""
        avg_score = (
            sum(w["attribution_score"] for w in windows) / len(windows)
            if windows else 0.0
        )

        return {
            "report_type": "business_attribution",
            "monitoring_level": self.monitoring_level.value,
            "analysis_mode": self.analysis_mode.value,
            "session_metrics": session_metrics,
            "window_count": len(windows),
            "avg_attribution_score": round(avg_score, 4),
            "windows": windows,
            "source_type": DataSourceType.ESTIMATED.value,
            "source_confidence": SourceConfidence.MEDIUM.value,
            "disclaimer": "本报告基于相关性分析，非绝对因果关系。",
        }
