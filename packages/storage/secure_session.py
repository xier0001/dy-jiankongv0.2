"""SecureSession: wraps SQLAlchemy Session with permission checks.

Prevents unauthorized writes based on the live room's monitoring_level
and analysis_mode. Anyone using db.add() through SecureSession will get
a PermissionError if the write is not allowed.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session, object_session

from packages.common.policy import PermissionPolicy
from packages.common.types import MonitoringLevel, AnalysisMode


class PermissionError(Exception):
    """Raised when a write is not allowed by the permission policy."""
    pass


class SecureSession:
    """Wraps a SQLAlchemy Session with permission enforcement.

    Usage:
        policy = PermissionPolicy(MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION)
        secure = SecureSession(session, policy)
        secure.add(comment_event)      # OK
        secure.add(commerce_funnel)    # raises PermissionError
    """

    def __init__(self, session: Session, policy: PermissionPolicy):
        self._session = session
        self._policy = policy

    @property
    def session(self) -> Session:
        """Access the underlying session (for queries)."""
        return self._session

    @property
    def policy(self) -> PermissionPolicy:
        return self._policy

    def add(self, instance: Any) -> None:
        """Add an instance to the session, checking permissions first.

        Raises PermissionError if the write is not allowed.
        """
        table_name = getattr(instance, "__tablename__", None)
        if table_name is None:
            # Not a mapped model, allow (e.g. plain Python objects)
            self._session.add(instance)
            return

        # Check L0 forbidden
        if self._policy.monitoring_level == MonitoringLevel.L0:
            if table_name in PermissionPolicy.L0_FORBIDDEN_TABLES:
                raise PermissionError(
                    f"L0 (public observation) cannot write to '{table_name}'. "
                    f"Blocked tables: {PermissionPolicy.L0_FORBIDDEN_TABLES}"
                )

        # Check L1 forbidden
        if self._policy.monitoring_level == MonitoringLevel.L1:
            if table_name in PermissionPolicy.L1_FORBIDDEN_TABLES:
                raise PermissionError(
                    f"L1 (authorized observation) cannot write to '{table_name}'. "
                    f"Blocked tables: {PermissionPolicy.L1_FORBIDDEN_TABLES}"
                )

        # Check conversion_attribution_windows requires business_attribution mode
        if table_name == "conversion_attribution_windows":
            if self._policy.analysis_mode != AnalysisMode.BUSINESS_ATTRIBUTION:
                raise PermissionError(
                    f"conversion_attribution_windows requires business_attribution mode, "
                    f"current mode: {self._policy.analysis_mode.value}"
                )

        self._session.add(instance)

    def add_all(self, instances: list[Any]) -> None:
        """Add multiple instances, checking each one."""
        for instance in instances:
            self.add(instance)

    def commit(self) -> None:
        self._session.commit()

    def rollback(self) -> None:
        self._session.rollback()

    def close(self) -> None:
        self._session.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self._session.rollback()
        self._session.close()
        return False
