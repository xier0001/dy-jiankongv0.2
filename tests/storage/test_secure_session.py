"""SecureSession tests: verify permission enforcement at DB write layer."""

import pytest
from datetime import datetime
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
from packages.common.types import MonitoringLevel, AnalysisMode
from packages.common.policy import PermissionPolicy
from packages.storage.secure_session import SecureSession, PermissionError


@pytest.fixture
def db():
    """In-memory database fixture."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture
def l0_room(db):
    """Create an L0 external observation room."""
    room = LiveRoom(
        room_url="https://example.com/l0",
        monitoring_level="L0",
        analysis_mode="external_observation",
    )
    db.add(room)
    db.commit()
    return room


@pytest.fixture
def l1_room(db):
    """Create an L1 authorized observation room."""
    room = LiveRoom(
        room_url="https://example.com/l1",
        monitoring_level="L1",
        analysis_mode="external_observation",
    )
    db.add(room)
    db.commit()
    return room


@pytest.fixture
def l2_room(db):
    """Create an L2 business attribution room."""
    room = LiveRoom(
        room_url="https://example.com/l2",
        monitoring_level="L2",
        analysis_mode="business_attribution",
    )
    db.add(room)
    db.commit()
    return room


class TestSecureSessionL0:
    """L0 permission tests."""

    def test_l0_cannot_write_commerce_funnel(self, db, l0_room):
        """L0 attempting to write CommerceFunnelSnapshot raises PermissionError."""
        policy = PermissionPolicy(MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION)
        secure = SecureSession(db, policy)

        session_record = LiveSession(room_id=l0_room.id, start_time=datetime.utcnow())
        db.add(session_record)
        db.commit()

        funnel = CommerceFunnelSnapshot(
            session_id=session_record.id,
            timestamp=datetime.utcnow(),
            product_id="P001",
        )

        with pytest.raises(PermissionError, match="L0.*cannot write.*commerce_funnel"):
            secure.add(funnel)

    def test_l0_cannot_write_attribution(self, db, l0_room):
        """L0 attempting to write ConversionAttributionWindow raises PermissionError."""
        policy = PermissionPolicy(MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION)
        secure = SecureSession(db, policy)

        session_record = LiveSession(room_id=l0_room.id, start_time=datetime.utcnow())
        db.add(session_record)
        db.commit()

        attr = ConversionAttributionWindow(
            session_id=session_record.id,
            window_start=datetime.utcnow(),
            window_end=datetime.utcnow(),
            attribution_score=0.5,
        )

        with pytest.raises(PermissionError, match="L0.*cannot write.*conversion_attribution"):
            secure.add(attr)

    def test_l0_can_write_comment_event(self, db, l0_room):
        """L0 can write CommentEvent (no permission block)."""
        policy = PermissionPolicy(MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION)
        secure = SecureSession(db, policy)

        session_record = LiveSession(room_id=l0_room.id, start_time=datetime.utcnow())
        db.add(session_record)
        db.commit()

        comment = CommentEvent(
            session_id=session_record.id,
            timestamp=datetime.utcnow(),
            content="test comment",
            source_type="public_observation",
            source_confidence="medium",
            permission_level="L0",
        )

        # Should not raise
        secure.add(comment)
        secure.commit()

        # Verify it was written
        count = db.query(CommentEvent).count()
        assert count == 1

    def test_l0_can_write_metric_snapshot(self, db, l0_room):
        """L0 can write LiveMetricSnapshot."""
        policy = PermissionPolicy(MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION)
        secure = SecureSession(db, policy)

        session_record = LiveSession(room_id=l0_room.id, start_time=datetime.utcnow())
        db.add(session_record)
        db.commit()

        snapshot = LiveMetricSnapshot(
            session_id=session_record.id,
            timestamp=datetime.utcnow(),
            viewer_count=100,
            source_type="public_observation",
            source_confidence="medium",
            permission_level="L0",
        )

        secure.add(snapshot)
        secure.commit()

        count = db.query(LiveMetricSnapshot).count()
        assert count == 1


class TestSecureSessionL1:
    """L1 permission tests (B2)."""

    def test_l1_cannot_write_commerce_funnel(self, db, l1_room):
        """L1 cannot write CommerceFunnelSnapshot."""
        policy = PermissionPolicy(MonitoringLevel.L1, AnalysisMode.EXTERNAL_OBSERVATION)
        secure = SecureSession(db, policy)

        session_record = LiveSession(room_id=l1_room.id, start_time=datetime.utcnow())
        db.add(session_record)
        db.commit()

        funnel = CommerceFunnelSnapshot(
            session_id=session_record.id,
            timestamp=datetime.utcnow(),
            product_id="P001",
        )

        with pytest.raises(PermissionError, match="L1.*cannot write.*commerce_funnel"):
            secure.add(funnel)

    def test_l1_cannot_write_attribution(self, db, l1_room):
        """L1 cannot write ConversionAttributionWindow."""
        policy = PermissionPolicy(MonitoringLevel.L1, AnalysisMode.EXTERNAL_OBSERVATION)
        secure = SecureSession(db, policy)

        session_record = LiveSession(room_id=l1_room.id, start_time=datetime.utcnow())
        db.add(session_record)
        db.commit()

        attr = ConversionAttributionWindow(
            session_id=session_record.id,
            window_start=datetime.utcnow(),
            window_end=datetime.utcnow(),
            attribution_score=0.5,
        )

        with pytest.raises(PermissionError, match="L1.*cannot write.*conversion_attribution"):
            secure.add(attr)

    def test_l1_can_write_metric_snapshot(self, db, l1_room):
        """L1 can write LiveMetricSnapshot."""
        policy = PermissionPolicy(MonitoringLevel.L1, AnalysisMode.EXTERNAL_OBSERVATION)
        secure = SecureSession(db, policy)

        session_record = LiveSession(room_id=l1_room.id, start_time=datetime.utcnow())
        db.add(session_record)
        db.commit()

        snapshot = LiveMetricSnapshot(
            session_id=session_record.id,
            timestamp=datetime.utcnow(),
            viewer_count=200,
        )

        secure.add(snapshot)
        secure.commit()

        count = db.query(LiveMetricSnapshot).count()
        assert count == 1

    def test_l1_can_write_comment_event(self, db, l1_room):
        """L1 can write CommentEvent."""
        policy = PermissionPolicy(MonitoringLevel.L1, AnalysisMode.EXTERNAL_OBSERVATION)
        secure = SecureSession(db, policy)

        session_record = LiveSession(room_id=l1_room.id, start_time=datetime.utcnow())
        db.add(session_record)
        db.commit()

        comment = CommentEvent(
            session_id=session_record.id,
            timestamp=datetime.utcnow(),
            content="l1 comment",
        )

        secure.add(comment)
        secure.commit()

        count = db.query(CommentEvent).count()
        assert count == 1

    def test_l1_can_write_purchase_intent(self, db, l1_room):
        """L1 external_observation can write PurchaseIntentWindow."""
        policy = PermissionPolicy(MonitoringLevel.L1, AnalysisMode.EXTERNAL_OBSERVATION)
        secure = SecureSession(db, policy)

        session_record = LiveSession(room_id=l1_room.id, start_time=datetime.utcnow())
        db.add(session_record)
        db.commit()

        intent = PurchaseIntentWindow(
            session_id=session_record.id,
            window_start=datetime.utcnow(),
            window_end=datetime.utcnow(),
            intent_score=0.6,
            source_type="inference",
            source_confidence="low",
            permission_level="L1",
        )

        secure.add(intent)
        secure.commit()

        count = db.query(PurchaseIntentWindow).count()
        assert count == 1


class TestSecureSessionL2:
    """L2 permission tests."""

    def test_l2_can_write_commerce_funnel(self, db, l2_room):
        """L2 can write CommerceFunnelSnapshot."""
        policy = PermissionPolicy(MonitoringLevel.L2, AnalysisMode.BUSINESS_ATTRIBUTION)
        secure = SecureSession(db, policy)

        session_record = LiveSession(room_id=l2_room.id, start_time=datetime.utcnow())
        db.add(session_record)
        db.commit()

        funnel = CommerceFunnelSnapshot(
            session_id=session_record.id,
            timestamp=datetime.utcnow(),
            product_id="P001",
            payment_count=50,
            payment_amount=100000,
            source_type="merchant_backend",
            source_confidence="verified",
            permission_level="L2",
        )

        secure.add(funnel)
        secure.commit()

        count = db.query(CommerceFunnelSnapshot).count()
        assert count == 1

    def test_l2_can_write_attribution(self, db, l2_room):
        """L2 business_attribution can write ConversionAttributionWindow."""
        policy = PermissionPolicy(MonitoringLevel.L2, AnalysisMode.BUSINESS_ATTRIBUTION)
        secure = SecureSession(db, policy)

        session_record = LiveSession(room_id=l2_room.id, start_time=datetime.utcnow())
        db.add(session_record)
        db.commit()

        attr = ConversionAttributionWindow(
            session_id=session_record.id,
            window_start=datetime.utcnow(),
            window_end=datetime.utcnow(),
            attribution_score=0.75,
            source_type="estimated",
            source_confidence="medium",
            permission_level="L2",
        )

        secure.add(attr)
        secure.commit()

        count = db.query(ConversionAttributionWindow).count()
        assert count == 1


class TestSecureSessionAddAll:
    """Test add_all batch permission checking."""

    def test_add_all_blocks_if_any_fails(self, db, l0_room):
        """add_all should block if any item is forbidden."""
        policy = PermissionPolicy(MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION)
        secure = SecureSession(db, policy)

        session_record = LiveSession(room_id=l0_room.id, start_time=datetime.utcnow())
        db.add(session_record)
        db.commit()

        comment = CommentEvent(
            session_id=session_record.id,
            timestamp=datetime.utcnow(),
            content="ok",
        )
        funnel = CommerceFunnelSnapshot(
            session_id=session_record.id,
            timestamp=datetime.utcnow(),
            product_id="P001",
        )

        with pytest.raises(PermissionError):
            secure.add_all([comment, funnel])
