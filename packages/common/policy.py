"""权限策略：根据 monitoring_level 和 analysis_mode 控制数据读写。"""

from __future__ import annotations

from typing import Any

from packages.common.types import MonitoringLevel, AnalysisMode


class PermissionPolicy:
    """权限策略引擎。

    根据直播间配置的 monitoring_level 和 analysis_mode，
    决定允许/禁止的数据写入和报告字段。
    """

    # ── L0 禁止写入的表 ──
    L0_FORBIDDEN_TABLES = frozenset({
        "commerce_funnel_snapshots",
        "conversion_attribution_windows",
    })

    # ── L1 禁止写入的表（L1 只能写授权范围内的数据，不能写经营数据） ──
    L1_FORBIDDEN_TABLES = frozenset({
        "commerce_funnel_snapshots",
        "conversion_attribution_windows",
    })

    # ── 外部模式禁止出现的报告字段 ──
    EXTERNAL_FORBIDDEN_REPORT_FIELDS = frozenset({
        "order_count",           # 下单人数
        "payment_count",         # 支付人数
        "payment_order_count",   # 支付订单数
        "payment_amount",        # 支付金额 / 成交金额
        "gmv",                   # GMV
        "refund_count",          # 退款人数
        "refund_amount",         # 退款金额
        "conversion_rate",       # 真实转化率
        "real_buyer_profile",    # 真实买家画像
    })

    # ── 全局禁止泄露的字段 ──
    GLOBAL_FORBIDDEN_FIELDS = frozenset({
        "cookie",
        "token",
        "webhook",
        "secret",
        "raw_json",
        "user_id_plain",         # 用户明文 ID
        "order_detail",          # 订单明细
    })

    def __init__(
        self,
        monitoring_level: MonitoringLevel,
        analysis_mode: AnalysisMode,
    ):
        self.monitoring_level = monitoring_level
        self.analysis_mode = analysis_mode

    # ── 写入权限检查 ──

    def can_write_table(self, table_name: str) -> bool:
        """检查当前权限等级是否允许写入指定表。

        L0: 禁止 commerce_funnel_snapshots, conversion_attribution_windows
        L1: 禁止 commerce_funnel_snapshots, conversion_attribution_windows
        L2/L3: 全部放行（raw_json 由 GLOBAL_FORBIDDEN_FIELDS 拦截）
        """
        if self.monitoring_level == MonitoringLevel.L0:
            return table_name not in self.L0_FORBIDDEN_TABLES
        if self.monitoring_level == MonitoringLevel.L1:
            return table_name not in self.L1_FORBIDDEN_TABLES
        # L2/L3 全部放行
        return True

    def can_write_commerce_data(self) -> bool:
        """检查是否允许写入经营数据（订单、支付、商品点击）。"""
        return self.monitoring_level in (
            MonitoringLevel.L2,
            MonitoringLevel.L3,
        )

    def can_generate_attribution(self) -> bool:
        """检查是否允许生成销售转化归因。"""
        return (
            self.analysis_mode == AnalysisMode.BUSINESS_ATTRIBUTION
            and self.monitoring_level in (MonitoringLevel.L2, MonitoringLevel.L3)
        )

    def can_generate_purchase_intent(self) -> bool:
        """检查是否允许生成购买意向指数。"""
        return self.analysis_mode == AnalysisMode.EXTERNAL_OBSERVATION

    # ── 报告字段过滤 ──

    def filter_report_fields(self, report: dict[str, Any]) -> dict[str, Any]:
        """过滤报告中不允许出现的字段。

        - 外部模式：移除真实经营指标
        - 全局：移除敏感字段
        """
        filtered = {}
        for key, value in report.items():
            # 全局禁止
            if key in self.GLOBAL_FORBIDDEN_FIELDS:
                continue
            # 外部模式禁止
            if (
                self.analysis_mode == AnalysisMode.EXTERNAL_OBSERVATION
                and key in self.EXTERNAL_FORBIDDEN_REPORT_FIELDS
            ):
                continue
            filtered[key] = value
        return filtered

    def validate_report(self, report: dict[str, Any]) -> list[str]:
        """校验报告是否符合权限规则，返回违规字段列表。"""
        violations = []
        for key in report:
            if key in self.GLOBAL_FORBIDDEN_FIELDS:
                violations.append(f"全局禁止字段: {key}")
            elif (
                self.analysis_mode == AnalysisMode.EXTERNAL_OBSERVATION
                and key in self.EXTERNAL_FORBIDDEN_REPORT_FIELDS
            ):
                violations.append(f"外部模式禁止字段: {key}")
        return violations

    # ── 数据标注 ──

    def required_annotations(self) -> dict[str, str]:
        """返回当前模式下数据必须携带的标注。"""
        return {
            "permission_level": self.monitoring_level.value,
            "analysis_mode": self.analysis_mode.value,
        }


    @classmethod
    def safe_for_external(cls) -> "PermissionPolicy":
        """创建外部观察模式的安全策略实例。"""
        return cls(MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION)

    # ── 飞书输出检查 ──

    @staticmethod
    def sanitize_for_feishu(data: dict[str, Any]) -> dict[str, Any]:
        """移除不允许发送到飞书的字段。"""
        return {
            k: v for k, v in data.items()
            if k not in PermissionPolicy.GLOBAL_FORBIDDEN_FIELDS
        }
