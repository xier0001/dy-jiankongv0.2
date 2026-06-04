"""模拟数据采集器：用于开发和测试。"""

from __future__ import annotations

import random
from datetime import datetime
from typing import Any

from packages.collector.base import BaseCollector, CollectorResult


# ── 模拟评论模板 ──
HIGH_INTENT_COMMENTS = [
    "多少钱", "怎么买", "链接在哪", "拍哪个", "有优惠吗",
    "库存还有吗", "怎么下单", "什么时候发货", "能便宜点吗",
    "这个多少钱", "我要买", "加购物车了", "已下单",
    "有没有券", "包邮吗", "几号链接",
]

BLOCKER_COMMENTS = [
    "打不开链接", "没库存了", "买不了", "太贵了",
    "看不到商品", "链接失效", "付款失败", "不想要了",
]

NEUTRAL_COMMENTS = [
    "主播好厉害", "今天天气不错", "第一次来看", "关注了",
    "666", "好看", "不错不错", "加油",
]

# ── 主播话术模板 ──
HOST_SPEECH_TEMPLATES = [
    {"type": "price_anchor", "content": "原价199，今天只要89"},
    {"type": "urgency", "content": "库存只剩最后100单了"},
    {"type": "order_guide", "content": "点击下方小黄车，3号链接直接拍"},
    {"type": "benefit", "content": "买一送一，限时福利"},
    {"type": "faq", "content": "有姐妹问尺码，我再说一次"},
    {"type": "social_proof", "content": "已经卖出5000单了"},
]


class MockCollector(BaseCollector):
    """模拟采集器：生成逼真的模拟数据。"""

    def __init__(self, seed: int | None = None):
        self.rng = random.Random(seed)

    def collect(self, room_url: str) -> CollectorResult:
        """采集单个直播间（模拟数据）。"""
        room_id = room_url.split("/")[-1] if "/" in room_url else "mock_room"

        # 模拟在线人数趋势
        base_viewers = self.rng.randint(100, 5000)
        viewer_count = base_viewers + self.rng.randint(-100, 500)

        # 模拟评论
        comments = self._generate_comments(count=self.rng.randint(10, 50))

        # 模拟主播话术
        speech_count = self.rng.randint(3, 8)
        host_speech = self.rng.sample(HOST_SPEECH_TEMPLATES, min(speech_count, len(HOST_SPEECH_TEMPLATES)))

        return CollectorResult(
            room_url=room_url,
            room_id=room_id,
            room_name=f"模拟直播间_{room_id}",
            is_live=True,
            viewer_count=max(0, viewer_count),
            like_count=self.rng.randint(100, 10000),
            share_count=self.rng.randint(10, 500),
            follow_count=self.rng.randint(5, 200),
            comments=comments,
            host_speech_nodes=host_speech,
            product_displays=[],
            source_type="public_observation",
            source_confidence="medium",
            permission_level="L0",
        )

    def collect_batch(self, room_urls: list[str]) -> list[CollectorResult]:
        """批量采集。"""
        return [self.collect(url) for url in room_urls]

    def _generate_comments(self, count: int) -> list[dict[str, Any]]:
        """生成模拟评论。"""
        comments = []
        for _ in range(count):
            roll = self.rng.random()
            if roll < 0.4:
                text = self.rng.choice(HIGH_INTENT_COMMENTS)
                intent = "high_intent"
            elif roll < 0.55:
                text = self.rng.choice(BLOCKER_COMMENTS)
                intent = "blocker"
            else:
                text = self.rng.choice(NEUTRAL_COMMENTS)
                intent = "neutral"

            comments.append({
                "content": text,
                "intent": intent,
                "timestamp": datetime.utcnow().isoformat(),
            })
        return comments
