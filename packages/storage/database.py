"""数据库连接管理。"""

from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from packages.storage.models import Base

_engine = None
_SessionLocal = None


def get_engine(url: str = "sqlite:///douyin_monitor.db"):
    """获取或创建数据库引擎。"""
    global _engine
    if _engine is None:
        _engine = create_engine(url, echo=False)
    return _engine


def get_session(url: str = "sqlite:///douyin_monitor.db") -> Session:
    """获取数据库会话。"""
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(bind=get_engine(url))
    return _SessionLocal()


def init_db(url: str = "sqlite:///douyin_monitor.db"):
    """初始化数据库表结构。"""
    engine = get_engine(url)
    Base.metadata.create_all(engine)
