"""关键词分析器：从评论中提取高频关键词和意图。"""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta
from typing import Any

from packages.common.types import DataSourceType, SourceConfidence


# ── 意图关键词库 ──
HIGH_INTENT_KEYWORDS = {
    "多少钱", "怎么买", "链接", "拍哪个", "下单", "购物车",
    "优惠", "券", "包邮", "库存", "便宜", "打折", "秒杀",
    "已下单", "已拍", "要买", "加购",
}

BLOCKER_KEYWORDS = {
    "打不开", "没库存", "买不了", "太贵", "失效", "付款失败",
    "不想要", "退货", "退款", "差评", "骗人",
}

NEGATIVE_KEYWORDS = {
    "差", "烂", "垃圾", "假", "骗", "坑", "投诉",
}

RISK_KEYWORDS = {
    "举报", "投诉", "假货", "骗子", "工商", "315",
}


class KeywordAnalyzer:
    """关键词分析器。"""

    def analyze_comments(
        self,
        comments: list[dict[str, Any]],
        window_minutes: int = 10,
    ) -> dict[str, Any]:
        """分析评论中的关键词。

        Args:
            comments: 评论列表，每条包含 content 和 intent
            window_minutes: 时间窗口长度（分钟）

        Returns:
            关键词分析结果
        """
        if not comments:
            return self._empty_result()

        # 统计词频
        all_words = []
        high_intent_count = 0
        blocker_count = 0
        negative_count = 0
        risk_count = 0

        for comment in comments:
            content = comment.get("content", "")
            intent = comment.get("intent", "neutral")

            # 按意图分类计数
            if intent == "high_intent":
                high_intent_count += 1
            elif intent == "blocker":
                blocker_count += 1

            # 关键词匹配
            for kw in HIGH_INTENT_KEYWORDS:
                if kw in content:
                    all_words.append(("high_intent", kw))
            for kw in BLOCKER_KEYWORDS:
                if kw in content:
                    all_words.append(("blocker", kw))
            for kw in NEGATIVE_KEYWORDS:
                if kw in content:
                    all_words.append(("negative", kw))
                    negative_count += 1
            for kw in RISK_KEYWORDS:
                if kw in content:
                    all_words.append(("risk", kw))
                    risk_count += 1

        # 统计各类型高频词
        intent_counter = Counter()
        blocker_counter = Counter()
        negative_counter = Counter()
        risk_counter = Counter()

        for category, word in all_words:
            if category == "high_intent":
                intent_counter[word] += 1
            elif category == "blocker":
                blocker_counter[word] += 1
            elif category == "negative":
                negative_counter[word] += 1
            elif category == "risk":
                risk_counter[word] += 1

        total = len(comments)

        return {
            "total_comments": total,
            "high_intent_count": high_intent_count,
            "blocker_count": blocker_count,
            "negative_count": negative_count,
            "risk_count": risk_count,
            "high_intent_ratio": round(high_intent_count / total, 4) if total else 0,
            "blocker_ratio": round(blocker_count / total, 4) if total else 0,
            "top_intent_keywords": intent_counter.most_common(10),
            "top_blocker_keywords": blocker_counter.most_common(10),
            "top_negative_keywords": negative_counter.most_common(5),
            "top_risk_keywords": risk_counter.most_common(5),
            "window_minutes": window_minutes,
            "source_type": DataSourceType.PUBLIC_OBSERVATION.value,
            "source_confidence": SourceConfidence.MEDIUM.value,
        }

    def extract_time_windows(
        self,
        comments: list[dict[str, Any]],
        window_minutes: int = 10,
    ) -> list[dict[str, Any]]:
        """将评论按时间窗口分组分析。"""
        if not comments:
            return []

        # 按时间排序
        sorted_comments = sorted(comments, key=lambda c: c.get("timestamp", ""))

        windows = []
        window_start = None
        window_comments = []

        for comment in sorted_comments:
            ts_str = comment.get("timestamp", "")
            try:
                ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00").rstrip("+00:00"))
            except (ValueError, AttributeError):
                ts = datetime.utcnow()

            if window_start is None:
                window_start = ts

            if ts - window_start > timedelta(minutes=window_minutes):
                if window_comments:
                    windows.append({
                        "window_start": window_start.isoformat(),
                        "window_end": (window_start + timedelta(minutes=window_minutes)).isoformat(),
                        "analysis": self.analyze_comments(window_comments, window_minutes),
                    })
                window_start = ts
                window_comments = []

            window_comments.append(comment)

        # 最后一个窗口
        if window_comments and window_start:
            windows.append({
                "window_start": window_start.isoformat(),
                "window_end": (window_start + timedelta(minutes=window_minutes)).isoformat(),
                "analysis": self.analyze_comments(window_comments, window_minutes),
            })

        return windows

    @staticmethod
    def _empty_result() -> dict[str, Any]:
        return {
            "total_comments": 0,
            "high_intent_count": 0,
            "blocker_count": 0,
            "negative_count": 0,
            "risk_count": 0,
            "high_intent_ratio": 0,
            "blocker_ratio": 0,
            "top_intent_keywords": [],
            "top_blocker_keywords": [],
            "top_negative_keywords": [],
            "top_risk_keywords": [],
            "window_minutes": 10,
            "source_type": DataSourceType.PUBLIC_OBSERVATION.value,
            "source_confidence": SourceConfidence.MEDIUM.value,
        }
