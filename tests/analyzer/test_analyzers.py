"""分析器测试：验证权限拦截、报告隔离、归因模型隔离。"""

import pytest
from datetime import datetime

from packages.common.types import MonitoringLevel, AnalysisMode
from packages.common.policy import PermissionPolicy
from packages.analyzer.business_attribution import BusinessAttributionAnalyzer
from packages.analyzer.external_observation import ExternalObservationAnalyzer
from packages.analyzer.purchase_intent import PurchaseIntentAnalyzer


# ════════════════════════════════════════════════════════════════
# PermissionPolicy 测试
# ════════════════════════════════════════════════════════════════

class TestPermissionPolicy:
    """权限策略测试。"""

    def test_l0_cannot_write_commerce_funnel(self):
        """L0 不能写入 commerce_funnel_snapshots。"""
        policy = PermissionPolicy(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        assert policy.can_write_table("commerce_funnel_snapshots") is False

    def test_l0_cannot_write_attribution(self):
        """L0 不能写入 conversion_attribution_windows。"""
        policy = PermissionPolicy(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        assert policy.can_write_table("conversion_attribution_windows") is False

    def test_l0_can_write_metrics(self):
        """L0 可以写入 live_metric_snapshots。"""
        policy = PermissionPolicy(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        assert policy.can_write_table("live_metric_snapshots") is True

    def test_l0_can_write_comments(self):
        """L0 可以写入 comment_events。"""
        policy = PermissionPolicy(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        assert policy.can_write_table("comment_events") is True

    def test_l2_can_write_commerce(self):
        """L2 可以写入经营数据。"""
        policy = PermissionPolicy(
            MonitoringLevel.L2, AnalysisMode.BUSINESS_ATTRIBUTION
        )
        assert policy.can_write_commerce_data() is True

    def test_l0_cannot_write_commerce(self):
        """L0 不能写入经营数据。"""
        policy = PermissionPolicy(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        assert policy.can_write_commerce_data() is False

    def test_l1_cannot_write_commerce(self):
        """L1 不能写入经营数据。"""
        policy = PermissionPolicy(
            MonitoringLevel.L1, AnalysisMode.EXTERNAL_OBSERVATION
        )
        assert policy.can_write_commerce_data() is False

    def test_l2_can_generate_attribution(self):
        """L2 business_attribution 模式可以生成归因。"""
        policy = PermissionPolicy(
            MonitoringLevel.L2, AnalysisMode.BUSINESS_ATTRIBUTION
        )
        assert policy.can_generate_attribution() is True

    def test_l0_cannot_generate_attribution(self):
        """L0 不能生成归因。"""
        policy = PermissionPolicy(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        assert policy.can_generate_attribution() is False

    def test_external_can_generate_purchase_intent(self):
        """外部模式可以生成购买意向。"""
        policy = PermissionPolicy(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        assert policy.can_generate_purchase_intent() is True

    def test_business_cannot_generate_purchase_intent(self):
        """自有模式不能生成购买意向。"""
        policy = PermissionPolicy(
            MonitoringLevel.L2, AnalysisMode.BUSINESS_ATTRIBUTION
        )
        assert policy.can_generate_purchase_intent() is False




    # ── L1 权限测试 (B2) ──

    def test_l1_cannot_write_commerce_funnel(self):
        """L1 不能写入 commerce_funnel_snapshots。"""
        policy = PermissionPolicy(
            MonitoringLevel.L1, AnalysisMode.EXTERNAL_OBSERVATION
        )
        assert policy.can_write_table("commerce_funnel_snapshots") is False

    def test_l1_cannot_write_attribution(self):
        """L1 不能写入 conversion_attribution_windows。"""
        policy = PermissionPolicy(
            MonitoringLevel.L1, AnalysisMode.EXTERNAL_OBSERVATION
        )
        assert policy.can_write_table("conversion_attribution_windows") is False

    def test_l1_can_write_metrics(self):
        """L1 可以写入 live_metric_snapshots。"""
        policy = PermissionPolicy(
            MonitoringLevel.L1, AnalysisMode.EXTERNAL_OBSERVATION
        )
        assert policy.can_write_table("live_metric_snapshots") is True

    def test_l1_can_write_comments(self):
        """L1 可以写入 comment_events。"""
        policy = PermissionPolicy(
            MonitoringLevel.L1, AnalysisMode.EXTERNAL_OBSERVATION
        )
        assert policy.can_write_table("comment_events") is True

    def test_l1_can_write_purchase_intent(self):
        """L1 external_observation 模式可以写入 purchase_intent_windows。"""
        policy = PermissionPolicy(
            MonitoringLevel.L1, AnalysisMode.EXTERNAL_OBSERVATION
        )
        assert policy.can_write_table("purchase_intent_windows") is True
class TestReportFieldFiltering:
    """报告字段过滤测试。"""

    def test_external_report_no_payment_fields(self):
        """外部模式报告不得出现支付人数、成交金额。"""
        policy = PermissionPolicy(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        report = {
            "viewer_count": 1000,
            "payment_count": 50,
            "payment_amount": 10000,
            "gmv": 50000,
            "comment_count": 200,
        }
        filtered = policy.filter_report_fields(report)

        assert "payment_count" not in filtered
        assert "payment_amount" not in filtered
        assert "gmv" not in filtered
        assert "viewer_count" in filtered
        assert "comment_count" in filtered

    def test_external_report_no_order_fields(self):
        """外部模式报告不得出现下单人数。"""
        policy = PermissionPolicy(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        report = {
            "order_count": 100,
            "conversion_rate": 0.05,
            "comment_count": 200,
        }
        filtered = policy.filter_report_fields(report)

        assert "order_count" not in filtered
        assert "conversion_rate" not in filtered
        assert "comment_count" in filtered

    def test_global_no_secrets(self):
        """所有模式报告不得出现密钥。"""
        policy = PermissionPolicy(
            MonitoringLevel.L3, AnalysisMode.BUSINESS_ATTRIBUTION
        )
        report = {
            "viewer_count": 1000,
            "cookie": "abc123",
            "token": "xyz789",
            "secret": "topsecret",
            "raw_json": "{...}",
        }
        filtered = policy.filter_report_fields(report)

        assert "cookie" not in filtered
        assert "token" not in filtered
        assert "secret" not in filtered
        assert "raw_json" not in filtered
        assert "viewer_count" in filtered

    def test_validate_report_violations(self):
        """校验报告违规字段。"""
        policy = PermissionPolicy(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        report = {
            "payment_count": 50,
            "gmv": 10000,
            "token": "abc",
        }
        violations = policy.validate_report(report)

        assert len(violations) == 3
        assert any("payment_count" in v for v in violations)
        assert any("gmv" in v for v in violations)
        assert any("token" in v for v in violations)

    def test_sanitize_for_feishu(self):
        """飞书输出必须脱敏。"""
        data = {
            "summary": "直播快报",
            "viewer_count": 1000,
            "cookie": "abc123",
            "token": "xyz789",
            "raw_json": "{...}",
        }
        sanitized = PermissionPolicy.sanitize_for_feishu(data)

        assert "summary" in sanitized
        assert "viewer_count" in sanitized
        assert "cookie" not in sanitized
        assert "token" not in sanitized
        assert "raw_json" not in sanitized


# ════════════════════════════════════════════════════════════════
# BusinessAttributionAnalyzer 测试
# ════════════════════════════════════════════════════════════════

class TestBusinessAttributionAnalyzer:
    """销售转化归因分析器测试。"""

    def test_only_business_mode(self):
        """仅 business_attribution 模式可用。"""
        with pytest.raises(ValueError, match="仅支持 business_attribution"):
            BusinessAttributionAnalyzer(
                MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
            )

    def test_only_l2_l3(self):
        """仅 L2/L3 权限可用。"""
        with pytest.raises(ValueError, match="仅支持 L2/L3"):
            BusinessAttributionAnalyzer(
                MonitoringLevel.L1, AnalysisMode.BUSINESS_ATTRIBUTION
            )

    def test_attribution_score_range(self):
        """归因得分在 0-1 范围内。"""
        analyzer = BusinessAttributionAnalyzer(
            MonitoringLevel.L2, AnalysisMode.BUSINESS_ATTRIBUTION
        )
        score = analyzer.calculate_attribution_score(
            high_intent_comment_growth=1.0,
            viewer_growth=1.0,
            product_click_growth=1.0,
            payment_growth=1.0,
            negative_comment_growth=0.0,
        )
        assert 0.0 <= score <= 1.0

    def test_analyze_window_returns_statement(self):
        """分析窗口返回相关性声明，不是绝对因果。"""
        analyzer = BusinessAttributionAnalyzer(
            MonitoringLevel.L2, AnalysisMode.BUSINESS_ATTRIBUTION
        )
        result = analyzer.analyze_window(
            window_start=datetime(2026, 6, 4, 20, 30),
            window_end=datetime(2026, 6, 4, 20, 40),
            metrics={
                "high_intent_comment_growth": 0.8,
                "viewer_growth": 0.5,
                "product_click_growth": 0.6,
                "payment_growth": 0.7,
                "negative_comment_growth": 0.1,
            },
        )
        assert "attribution_score" in result
        assert "相关性分析" in result["report_statement"]
        assert "非绝对因果" in result["report_statement"]
        assert result["permission_level"] == "L2"

    def test_generate_report_has_disclaimer(self):
        """报告必须包含免责声明。"""
        analyzer = BusinessAttributionAnalyzer(
            MonitoringLevel.L2, AnalysisMode.BUSINESS_ATTRIBUTION
        )
        report = analyzer.generate_report(
            session_metrics={"viewer_count": 1000},
            windows=[],
        )
        assert "disclaimer" in report
        assert "相关性分析" in report["disclaimer"]


# ════════════════════════════════════════════════════════════════
# ExternalObservationAnalyzer 测试
# ════════════════════════════════════════════════════════════════

class TestExternalObservationAnalyzer:
    """外部竞品观察分析器测试。"""

    def test_only_external_mode(self):
        """仅 external_observation 模式可用。"""
        with pytest.raises(ValueError, match="仅支持 external_observation"):
            ExternalObservationAnalyzer(
                MonitoringLevel.L2, AnalysisMode.BUSINESS_ATTRIBUTION
            )

    def test_report_no_real_metrics(self):
        """报告不得包含真实经营指标。"""
        analyzer = ExternalObservationAnalyzer(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        obs = analyzer.analyze_public_metrics(
            viewer_trend="rising",
            comment_activity="high",
            host_emphasis=["限时优惠", "库存紧张"],
            keywords={"high_intent": ["多少钱", "链接"]},
        )
        report = analyzer.generate_report([obs])

        assert "payment_count" not in str(report)
        assert "payment_amount" not in str(report)
        assert "gmv" not in str(report)
        assert "order_count" not in str(report)

    def test_report_has_disclaimer(self):
        """报告必须包含免责声明。"""
        analyzer = ExternalObservationAnalyzer(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        report = analyzer.generate_report([])

        assert "disclaimer" in report
        assert "公开观察" in report["disclaimer"]
        assert "不代表真实成交" in report["disclaimer"]

    def test_report_has_forbidden_note(self):
        """报告必须包含禁止说明。"""
        analyzer = ExternalObservationAnalyzer(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        report = analyzer.generate_report([])

        assert "forbidden_note" in report

    def test_observation_uses_correct_labels(self):
        """观察数据使用正确的标签。"""
        analyzer = ExternalObservationAnalyzer(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        obs = analyzer.analyze_public_metrics()

        assert obs["source_type"] == "public_observation"
        assert obs["source_confidence"] == "medium"
        assert obs["permission_level"] == "L0"


# ════════════════════════════════════════════════════════════════
# PurchaseIntentAnalyzer 测试
# ════════════════════════════════════════════════════════════════

class TestPurchaseIntentAnalyzer:
    """购买意向指数分析器测试。"""

    def test_only_external_mode(self):
        """仅 external_observation 模式可用。"""
        with pytest.raises(ValueError, match="仅支持 external_observation"):
            PurchaseIntentAnalyzer(
                MonitoringLevel.L2, AnalysisMode.BUSINESS_ATTRIBUTION
            )

    def test_intent_score_range(self):
        """意向指数在 0-1 范围内。"""
        analyzer = PurchaseIntentAnalyzer(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        score = analyzer.calculate_intent_score(
            high_intent_comment_growth=1.0,
            price_comment_growth=1.0,
            viewer_growth=1.0,
            host_order_guide_freq=1.0,
            product_repeat_freq=1.0,
            blocker_comment_growth=0.0,
        )
        assert 0.0 <= score <= 1.0

    def test_analyze_window_no_real_metrics(self):
        """分析结果不得包含真实经营指标。"""
        analyzer = PurchaseIntentAnalyzer(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        result = analyzer.analyze_window(
            window_start=datetime(2026, 6, 4, 20, 30),
            window_end=datetime(2026, 6, 4, 20, 40),
            metrics={
                "high_intent_comment_growth": 0.8,
                "price_comment_growth": 0.5,
                "viewer_growth": 0.3,
            },
            driver_keywords=["多少钱", "链接"],
            blocker_keywords=["打不开"],
        )

        assert "payment_count" not in str(result)
        assert "payment_amount" not in str(result)
        assert "gmv" not in str(result)
        assert result["source_type"] == "inference"
        assert result["source_confidence"] == "low"

    def test_judgment_uses推测语言(self):
        """判断结果使用推测语言，不是确定性语言。"""
        analyzer = PurchaseIntentAnalyzer(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        result = analyzer.analyze_window(
            window_start=datetime(2026, 6, 4, 20, 30),
            window_end=datetime(2026, 6, 4, 20, 40),
            metrics={"high_intent_comment_growth": 0.9},
        )

        assert "可能" in result["intent_judgment"] or "意向" in result["intent_judgment"]
        assert "成交" not in result["intent_judgment"]
        assert "支付" not in result["intent_judgment"]

    def test_report_has_disclaimer(self):
        """报告必须包含免责声明。"""
        analyzer = PurchaseIntentAnalyzer(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        report = analyzer.generate_report([])

        assert "disclaimer" in report
        assert "公开观察" in report["disclaimer"]
        assert "不代表真实成交" in report["disclaimer"]

    def test_report_has_forbidden_note(self):
        """报告必须包含禁止说明。"""
        analyzer = PurchaseIntentAnalyzer(
            MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
        )
        report = analyzer.generate_report([])

        assert "forbidden_note" in report
