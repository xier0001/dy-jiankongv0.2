"""数据模型 V0.2：双模式直播监控。

基于 V0.1 的表结构，新增：
- live_rooms: monitoring_level, analysis_mode, permission_note, data_policy
- 所有采集表: source_type, source_confidence, permission_level
- 新增: purchase_intent_windows（外部直播间购买意向）
- conversion_attribution_windows: 仅 business_attribution 模式
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Text,
    DateTime,
    ForeignKey,
    Index,
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


# ════════════════════════════════════════════════════════════════
# 直播间
# ════════════════════════════════════════════════════════════════

class LiveRoom(Base):
    """直播间配置。"""
    __tablename__ = "live_rooms"

    id = Column(Integer, primary_key=True, autoincrement=True)
    room_url = Column(String(512), nullable=False)
    room_id = Column(String(128), nullable=True)
    room_name = Column(String(256), nullable=True)

    # ── V0.2 新增：双模式字段 ──
    monitoring_level = Column(
        String(4), nullable=False, default="L0",
        comment="权限等级: L0/L1/L2/L3",
    )
    analysis_mode = Column(
        String(64), nullable=False, default="external_observation",
        comment="分析模式: external_observation / business_attribution",
    )
    permission_note = Column(
        Text, nullable=True,
        comment="授权说明或备注",
    )
    data_policy = Column(
        String(32), nullable=False, default="public_only",
        comment="数据策略: public_only / authorized / merchant_internal",
    )

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    sessions = relationship("LiveSession", back_populates="room")


# ════════════════════════════════════════════════════════════════
# 直播场次
# ════════════════════════════════════════════════════════════════

class LiveSession(Base):
    """直播场次。"""
    __tablename__ = "live_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    room_id = Column(Integer, ForeignKey("live_rooms.id"), nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=True)
    status = Column(String(32), default="live")  # live / ended / error

    # 可信度标注
    source_type = Column(String(32), nullable=True)
    source_confidence = Column(String(16), nullable=True)
    permission_level = Column(String(4), nullable=True)

    room = relationship("LiveRoom", back_populates="sessions")


# ════════════════════════════════════════════════════════════════
# 通用采集表：在线/互动快照
# ════════════════════════════════════════════════════════════════

class LiveMetricSnapshot(Base):
    """在线人数、点赞、分享、关注等快照。两种模式均可使用。"""
    __tablename__ = "live_metric_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("live_sessions.id"), nullable=False)
    timestamp = Column(DateTime, nullable=False)

    viewer_count = Column(Integer, nullable=True, comment="当前在线人数")
    like_count = Column(Integer, nullable=True, comment="点赞数")
    share_count = Column(Integer, nullable=True, comment="分享数")
    follow_count = Column(Integer, nullable=True, comment="新增关注数")

    # 可信度标注
    source_type = Column(String(32), nullable=True)
    source_confidence = Column(String(16), nullable=True)
    permission_level = Column(String(4), nullable=True)

    __table_args__ = (
        Index("ix_metric_session_time", "session_id", "timestamp"),
    )


# ════════════════════════════════════════════════════════════════
# 评论事件
# ════════════════════════════════════════════════════════════════

class CommentEvent(Base):
    """评论/弹幕事件（脱敏）。两种模式均可使用。"""
    __tablename__ = "comment_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("live_sessions.id"), nullable=False)
    timestamp = Column(DateTime, nullable=False)

    content = Column(Text, nullable=False, comment="评论内容（已脱敏）")
    intent_label = Column(String(64), nullable=True, comment="意图标签")
    sentiment = Column(String(16), nullable=True, comment="情绪: positive/negative/neutral")

    # 可信度标注
    source_type = Column(String(32), nullable=True)
    source_confidence = Column(String(16), nullable=True)
    permission_level = Column(String(4), nullable=True)

    __table_args__ = (
        Index("ix_comment_session_time", "session_id", "timestamp"),
    )


# ════════════════════════════════════════════════════════════════
# 经营漏斗快照（仅自有/授权）
# ════════════════════════════════════════════════════════════════

class CommerceFunnelSnapshot(Base):
    """商品曝光、点击、创建订单、支付、退款等漏斗数据。仅自有/授权模式。"""
    __tablename__ = "commerce_funnel_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("live_sessions.id"), nullable=False)
    timestamp = Column(DateTime, nullable=False)

    product_id = Column(String(128), nullable=True, comment="商品 ID")
    product_name = Column(String(256), nullable=True, comment="商品名称")
    impression_count = Column(Integer, nullable=True, comment="曝光次数")
    click_count = Column(Integer, nullable=True, comment="点击次数")
    order_count = Column(Integer, nullable=True, comment="创建订单数")
    payment_count = Column(Integer, nullable=True, comment="支付人数")
    payment_order_count = Column(Integer, nullable=True, comment="支付订单数")
    payment_amount = Column(Integer, nullable=True, comment="支付金额（分）")
    refund_count = Column(Integer, nullable=True, comment="退款人数")
    refund_amount = Column(Integer, nullable=True, comment="退款金额（分）")

    # 可信度标注
    source_type = Column(String(32), nullable=True)
    source_confidence = Column(String(16), nullable=True)
    permission_level = Column(String(4), nullable=True)

    __table_args__ = (
        Index("ix_commerce_session_time", "session_id", "timestamp"),
    )


# ════════════════════════════════════════════════════════════════
# 关键词窗口
# ════════════════════════════════════════════════════════════════

class KeywordWindow(Base):
    """按时间窗口统计的高频关键词。两种模式均可使用。"""
    __tablename__ = "keyword_windows"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("live_sessions.id"), nullable=False)
    window_start = Column(DateTime, nullable=False)
    window_end = Column(DateTime, nullable=False)

    keyword = Column(String(128), nullable=False)
    count = Column(Integer, nullable=False, default=0)
    intent = Column(String(64), nullable=True, comment="意图分类")
    source = Column(String(32), nullable=True, comment="来源: comment/speech/product")

    # 可信度标注
    source_type = Column(String(32), nullable=True)
    source_confidence = Column(String(16), nullable=True)
    permission_level = Column(String(4), nullable=True)

    __table_args__ = (
        Index("ix_keyword_session_window", "session_id", "window_start"),
    )


# ════════════════════════════════════════════════════════════════
# 销售转化归因窗口（仅自有/授权）
# ════════════════════════════════════════════════════════════════

class ConversionAttributionWindow(Base):
    """销售转化归因结果。仅 business_attribution 模式可用。"""
    __tablename__ = "conversion_attribution_windows"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("live_sessions.id"), nullable=False)
    window_start = Column(DateTime, nullable=False)
    window_end = Column(DateTime, nullable=False)

    attribution_score = Column(Float, nullable=False, comment="归因得分 0-1")
    main_drivers = Column(Text, nullable=True, comment="主要驱动因素 JSON")
    main_blockers = Column(Text, nullable=True, comment="主要阻塞因素 JSON")
    evidence_metrics = Column(Text, nullable=True, comment="证据指标 JSON")

    # 可信度标注
    source_type = Column(String(32), nullable=True)
    source_confidence = Column(String(16), nullable=True)
    permission_level = Column(String(4), nullable=True)

    __table_args__ = (
        Index("ix_attr_session_window", "session_id", "window_start"),
    )


# ════════════════════════════════════════════════════════════════
# 购买意向窗口（仅外部观察）
# ════════════════════════════════════════════════════════════════

class PurchaseIntentWindow(Base):
    """外部直播间购买意向指数。仅 external_observation 模式可用。"""
    __tablename__ = "purchase_intent_windows"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("live_sessions.id"), nullable=False)
    window_start = Column(DateTime, nullable=False)
    window_end = Column(DateTime, nullable=False)

    intent_score = Column(Float, nullable=False, comment="购买意向指数 0-1")
    driver_keywords = Column(Text, nullable=True, comment="驱动关键词 JSON")
    blocker_keywords = Column(Text, nullable=True, comment="阻塞关键词 JSON")
    observation_note = Column(Text, nullable=True, comment="观察说明")

    # 可信度标注
    source_type = Column(String(32), nullable=True)
    source_confidence = Column(String(16), nullable=True)
    permission_level = Column(String(4), nullable=True)

    __table_args__ = (
        Index("ix_intent_session_window", "session_id", "window_start"),
    )


# ════════════════════════════════════════════════════════════════
# 主播画像
# ════════════════════════════════════════════════════════════════

class HostProfile(Base):
    """主播画像。两种模式均可使用，但口径不同。"""
    __tablename__ = "host_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    room_id = Column(Integer, ForeignKey("live_rooms.id"), nullable=False)
    profile_date = Column(DateTime, nullable=False)

    traffic_score = Column(Float, nullable=True, comment="流量能力分")
    retention_score = Column(Float, nullable=True, comment="留人能力分")
    interaction_score = Column(Float, nullable=True, comment="互动能力分")
    conversion_score = Column(Float, nullable=True, comment="转化能力分")
    risk_score = Column(Float, nullable=True, comment="风险分")
    category_fit = Column(String(128), nullable=True, comment="品类适配")
    summary = Column(Text, nullable=True, comment="画像摘要")

    # 可信度标注
    source_type = Column(String(32), nullable=True)
    source_confidence = Column(String(16), nullable=True)
    permission_level = Column(String(4), nullable=True)


# ════════════════════════════════════════════════════════════════
# 消费人群画像
# ════════════════════════════════════════════════════════════════

class AudienceProfile(Base):
    """消费人群画像。自有做聚合画像；外部做需求倾向。"""
    __tablename__ = "audience_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    room_id = Column(Integer, ForeignKey("live_rooms.id"), nullable=False)
    profile_date = Column(DateTime, nullable=False)

    city_distribution = Column(Text, nullable=True, comment="城市分布 JSON")
    age_distribution = Column(Text, nullable=True, comment="年龄分布 JSON")
    gender_distribution = Column(Text, nullable=True, comment="性别分布 JSON")
    price_sensitivity = Column(Float, nullable=True, comment="价格敏感度")
    interests = Column(Text, nullable=True, comment="兴趣标签 JSON")
    pain_points = Column(Text, nullable=True, comment="投诉/痛点 JSON")
    summary = Column(Text, nullable=True, comment="画像摘要")

    # 可信度标注
    source_type = Column(String(32), nullable=True)
    source_confidence = Column(String(16), nullable=True)
    permission_level = Column(String(4), nullable=True)
