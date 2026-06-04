"""外部观察直播间：购买意向指数分析器。

适用前提：没有订单和支付数据，只能基于公开评论、公开在线、
主播话术、商品展示频次进行推测。

注意：不能输出"成交提升"、"支付人数"，只能输出"购买意向可能上升"。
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


class PurchaseIntentAnalyzer:
    """购买意向指数分析器。仅外部观察模式可用。"""

    # 购买意向指数权重
    WEIGHTS = {
        "high_intent_comment_growth": 0.35,
        "price_comment_growth": 0.20,
        "viewer_growth": 0.15,
        "host_order_guide_freq": 0.15,
        "product_repeat_freq": 0.10,
        "blocker_comment_growth": -0.05,
    }

    def __init__(
        self,
        monitoring_level: MonitoringLevel,
        analysis_mode: AnalysisMode,
    ):
        if analysis_mode != AnalysisMode.EXTERNAL_OBSERVATION:
            raise ValueError(
                f"PurchaseIntentAnalyzer 仅支持 external_observation 模式，"
                f"当前模式: {analysis_mode.value}"
            )
        self.monitoring_level = monitoring_level
        self.analysis_mode = analysis_mode

    def calculate_intent_score(
        self,
        high_intent_comment_growth: float = 0.0,
        price_comment_growth: float = 0.0,
        viewer_growth: float = 0.0,
        host_order_guide_freq: float = 0.0,
        product_repeat_freq: float = 0.0,
        blocker_comment_growth: float = 0.0,
    ) -> float:
        """计算购买意向指数。"""
        score = (
            self.WEIGHTS["high_intent_comment_growth"] * high_intent_comment_growth
            + self.WEIGHTS["price_comment_growth"] * price_comment_growth
            + self.WEIGHTS["viewer_growth"] * viewer_growth
            + self.WEIGHTS["host_order_guide_freq"] * host_order_guide_freq
            + self.WEIGHTS["product_repeat_freq"] * product_repeat_freq
            + self.WEIGHTS["blocker_comment_growth"] * blocker_comment_growth
        )
        return max(0.0, min(1.0, score))

    def analyze_window(
        self,
        window_start: datetime,
        window_end: datetime,
        metrics: dict[str, float],
        driver_keywords: list[str] | None = None,
        blocker_keywords: list[str] | None = None,
    ) -> dict[str, Any]:
        """分析单个时间窗口的购买意向。"""
        score = self.calculate_intent_score(**{
            k: metrics.get(k, 0.0) for k in self.WEIGHTS
        })

        # 判断意向趋势
        if score >= 0.7:
            intent_judgment = "购买意向可能明显上升"
        elif score >= 0.4:
            intent_judgment = "购买意向可能上升"
        elif score >= 0.2:
            intent_judgment = "购买意向平稳"
        else:
            intent_judgment = "购买意向可能较低"

        return {
            "window_start": window_start.isoformat(),
            "window_end": window_end.isoformat(),
            "intent_score": round(score, 4),
            "driver_keywords": driver_keywords or [],
            "blocker_keywords": blocker_keywords or [],
            "intent_judgment": intent_judgment,
            "source_type": DataSourceType.INFERENCE.value,
            "source_confidence": SourceConfidence.LOW.value,
            "permission_level": self.monitoring_level.value,
            "analysis_mode": self.analysis_mode.value,
            "observation_note": (
                f"{intent_judgment}（得分 {score:.2f}），"
                f"但无法判断真实下单人数、支付人数或成交金额。"
            ),
        }

    def generate_report(
        self,
        windows: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """生成购买意向报告。

        注意：报告中不得出现真实经营指标。
        """
        avg_score = (
            sum(w["intent_score"] for w in windows) / len(windows)
            if windows else 0.0
        )

        # 汇总驱动词和阻塞词
        all_drivers = []
        all_blockers = []
        for w in windows:
            all_drivers.extend(w.get("driver_keywords", []))
            all_blockers.extend(w.get("blocker_keywords", []))

        return {
            "report_type": "purchase_intent",
            "monitoring_level": self.monitoring_level.value,
            "analysis_mode": self.analysis_mode.value,
            "window_count": len(windows),
            "avg_intent_score": round(avg_score, 4),
            "top_driver_keywords": list(set(all_drivers)),
            "top_blocker_keywords": list(set(all_blockers)),
            "windows": windows,
            "source_type": DataSourceType.INFERENCE.value,
            "source_confidence": SourceConfidence.LOW.value,
            "disclaimer": (
                "本报告基于公开观察数据，包含购买意向推测，"
                "不代表真实成交情况。"
            ),
            "forbidden_note": (
                "本报告不包含真实下单人数、支付人数、成交金额、GMV。"
            ),
        }
