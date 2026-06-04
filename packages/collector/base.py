"""采集器基类。"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class CollectorResult:
    """采集结果。"""
    room_url: str
    room_id: str | None = None
    room_name: str | None = None
    timestamp: datetime = field(default_factory=datetime.utcnow)

    # 公开状态
    is_live: bool = False
    viewer_count: int | None = None
    like_count: int | None = None
    share_count: int | None = None
    follow_count: int | None = None

    # 公开评论
    comments: list[dict[str, Any]] = field(default_factory=list)

    # 主播话术节点
    host_speech_nodes: list[dict[str, Any]] = field(default_factory=list)

    # 商品展示
    product_displays: list[dict[str, Any]] = field(default_factory=list)

    # 元数据
    source_type: str = "public_observation"
    source_confidence: str = "medium"
    permission_level: str = "L0"


class BaseCollector(ABC):
    """采集器基类。"""

    @abstractmethod
    def collect(self, room_url: str) -> CollectorResult:
        """采集单个直播间的公开数据。"""
        ...

    @abstractmethod
    def collect_batch(self, room_urls: list[str]) -> list[CollectorResult]:
        """批量采集。"""
        ...
