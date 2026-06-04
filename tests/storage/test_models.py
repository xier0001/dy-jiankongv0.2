"""数据模型测试：验证双模式字段和权限约束。"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from packages.storage.models import (
    Base,
    LiveRoom,
    LiveSession,
    LiveMetricSnapshot,
    CommentEvent,
    CommerceFunnelSnapshot,
    ConversionAttributionWindow,
    PurchaseIntentWindow,
)
from datetime import datetime
from packages.common.types import MonitoringLevel, AnalysisMode


@pytest.fixture
def db():
    """内存数据库 fixture。"""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


class TestLiveRoomDualMode:
    """测试直播间双模式字段。"""

    def test_create_room_with_default_mode(self, db):
        """默认创建 L0 外部观察模式。"""
        room = LiveRoom(room_url="https://example.com/room1")
        db.add(room)
        db.commit()

        assert room.monitoring_level == "L0"
        assert room.analysis_mode == "external_observation"
        assert room.data_policy == "public_only"

    def test_create_room_with_business_mode(self, db):
        """创建 L2 自有经营模式。"""
        room = LiveRoom(
            room_url="https://example.com/room2",
            monitoring_level="L2",
            analysis_mode="business_attribution",
            data_policy="merchant_internal",
            permission_note="商家授权",
        )
        db.add(room)
        db.commit()

        assert room.monitoring_level == "L2"
        assert room.analysis_mode == "business_attribution"
        assert room.data_policy == "merchant_internal"
        assert room.permission_note == "商家授权"

    def test_all_monitoring_levels(self, db):
        """支持 L0-L3 所有等级。"""
        for level in ["L0", "L1", "L2", "L3"]:
            room = LiveRoom(
                room_url=f"https://example.com/room_{level}",
                monitoring_level=level,
            )
            db.add(room)
        db.commit()

        rooms = db.query(LiveRoom).all()
        assert len(rooms) == 4


class TestDataSourceAnnotation:
    """测试数据可信度标注。"""

    def test_metric_snapshot_has_annotations(self, db):
        """快照数据必须带 source_type、source_confidence、permission_level。"""
        room = LiveRoom(room_url="https://example.com/room1")
        db.add(room)
        db.commit()

        session = LiveSession(room_id=room.id, start_time=datetime.utcnow())
        db.add(session)
        db.commit()

        snapshot = LiveMetricSnapshot(
            session_id=session.id,
            timestamp=datetime.utcnow(),
            viewer_count=100,
            source_type="public_observation",
            source_confidence="medium",
            permission_level="L0",
        )
        db.add(snapshot)
        db.commit()

        assert snapshot.source_type == "public_observation"
        assert snapshot.source_confidence == "medium"
        assert snapshot.permission_level == "L0"

    def test_comment_has_annotations(self, db):
        """评论数据必须带标注。"""
        room = LiveRoom(room_url="https://example.com/room1")
        db.add(room)
        db.commit()

        session = LiveSession(room_id=room.id, start_time=datetime.utcnow())
        db.add(session)
        db.commit()

        comment = CommentEvent(
            session_id=session.id,
            timestamp=datetime.utcnow(),
            content="多少钱",
            intent_label="high_intent",
            source_type="public_observation",
            source_confidence="medium",
            permission_level="L0",
        )
        db.add(comment)
        db.commit()

        assert comment.source_type == "public_observation"


class TestCommerceFunnelPermission:
    """测试经营漏斗表的权限约束。"""

    def test_commerce_funnel_exists(self, db):
        """commerce_funnel_snapshots 表可正常创建和写入。"""
        room = LiveRoom(
            room_url="https://example.com/room1",
            monitoring_level="L2",
            analysis_mode="business_attribution",
        )
        db.add(room)
        db.commit()

        session = LiveSession(room_id=room.id, start_time=datetime.utcnow())
        db.add(session)
        db.commit()

        funnel = CommerceFunnelSnapshot(
            session_id=session.id,
            timestamp=datetime.utcnow(),
            product_id="P001",
            product_name="测试商品",
            impression_count=1000,
            click_count=200,
            order_count=50,
            payment_count=30,
            payment_order_count=35,
            payment_amount=1842000,
            source_type="merchant_backend",
            source_confidence="verified",
            permission_level="L2",
        )
        db.add(funnel)
        db.commit()

        assert funnel.payment_amount == 1842000


class TestAttributionWindowPermission:
    """测试转化归因窗口的权限约束。"""

    def test_attribution_window_for_business_mode(self, db):
        """business_attribution 模式可创建转化归因窗口。"""
        room = LiveRoom(
            room_url="https://example.com/room1",
            monitoring_level="L2",
            analysis_mode="business_attribution",
        )
        db.add(room)
        db.commit()

        session = LiveSession(room_id=room.id, start_time=datetime.utcnow())
        db.add(session)
        db.commit()

        attr = ConversionAttributionWindow(
            session_id=session.id,
            window_start=datetime(2026, 6, 4, 20, 30, 0),
            window_end=datetime(2026, 6, 4, 20, 40, 0),
            attribution_score=0.75,
            source_type="estimated",
            source_confidence="medium",
            permission_level="L2",
        )
        db.add(attr)
        db.commit()

        assert attr.attribution_score == 0.75

    def test_purchase_intent_for_external_mode(self, db):
        """external_observation 模式可创建购买意向窗口。"""
        room = LiveRoom(
            room_url="https://example.com/room1",
            monitoring_level="L0",
            analysis_mode="external_observation",
        )
        db.add(room)
        db.commit()

        session = LiveSession(room_id=room.id, start_time=datetime.utcnow())
        db.add(session)
        db.commit()

        intent = PurchaseIntentWindow(
            session_id=session.id,
            window_start=datetime(2026, 6, 4, 20, 30, 0),
            window_end=datetime(2026, 6, 4, 20, 40, 0),
            intent_score=0.65,
            source_type="inference",
            source_confidence="low",
            permission_level="L0",
        )
        db.add(intent)
        db.commit()

        assert intent.intent_score == 0.65
