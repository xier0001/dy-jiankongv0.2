"""External reporter tests."""

import pytest
from packages.reporter.external_reporter import ExternalReporter


class TestExternalReporter:
    def test_generate_report_structure(self):
        reporter = ExternalReporter()
        report = reporter.generate_quick_report(
            room_name="Test Room",
            collector_result={
                "is_live": True,
                "viewer_count": 1000,
                "like_count": 5000,
                "share_count": 100,
                "follow_count": 50,
                "host_speech_nodes": [
                    {"type": "price_anchor", "content": "was 199 now 89"},
                    {"type": "urgency", "content": "only 100 left"},
                ],
            },
            keyword_analysis={
                "total_comments": 100,
                "high_intent_count": 40,
                "high_intent_ratio": 0.4,
                "top_intent_keywords": [("duo_shao_qian", 10)],
                "top_blocker_keywords": [("da_bu_kai", 2)],
            },
            purchase_intent={
                "avg_intent_score": 0.55,
                "top_driver_keywords": ["duo_shao_qian", "zen_me_mai"],
            },
        )
        assert report["report_type"] == "external_observation_quick"
        assert report["room_name"] == "Test Room"
        assert "disclaimer" in report
        assert "public_performance" in report
        assert "comment_analysis" in report
        assert "purchase_intent" in report

    def test_report_no_real_metrics(self):
        reporter = ExternalReporter()
        report = reporter.generate_quick_report(
            room_name="Test",
            collector_result={"is_live": True, "viewer_count": 500,
                              "host_speech_nodes": []},
            keyword_analysis={"total_comments": 10, "high_intent_count": 3,
                              "high_intent_ratio": 0.3,
                              "top_intent_keywords": [], "top_blocker_keywords": []},
            purchase_intent={"avg_intent_score": 0.3, "top_driver_keywords": []},
        )
        report_str = str(report)
        assert "payment_count" not in report_str
        assert "payment_amount" not in report_str
        assert "gmv" not in report_str
        assert "order_count" not in report_str

    def test_report_has_disclaimer(self):
        reporter = ExternalReporter()
        report = reporter.generate_quick_report(
            room_name="Test",
            collector_result={"is_live": True, "viewer_count": 500,
                              "host_speech_nodes": []},
            keyword_analysis={"total_comments": 0, "high_intent_count": 0,
                              "high_intent_ratio": 0,
                              "top_intent_keywords": [], "top_blocker_keywords": []},
            purchase_intent={"avg_intent_score": 0, "top_driver_keywords": []},
        )
        assert "disclaimer" in report
        assert "public observation" in report["disclaimer"].lower() or "speculation" in report["disclaimer"].lower()

    def test_format_text_report(self):
        reporter = ExternalReporter()
        report = reporter.generate_quick_report(
            room_name="Test Room",
            collector_result={"is_live": True, "viewer_count": 800,
                              "like_count": 3000, "share_count": 50,
                              "follow_count": 20,
                              "host_speech_nodes": [
                                  {"type": "price_anchor", "content": "x"},
                              ]},
            keyword_analysis={"total_comments": 50, "high_intent_count": 20,
                              "high_intent_ratio": 0.4,
                              "top_intent_keywords": [("qian", 5)],
                              "top_blocker_keywords": []},
            purchase_intent={"avg_intent_score": 0.45,
                             "top_driver_keywords": ["qian"]},
        )
        text = reporter.format_text_report(report)
        assert "Competitive" in text
        assert "Test Room" in text
        assert "disclaimer" not in text.lower() or "public observation" in text.lower()

    def test_host_speech_summary(self):
        reporter = ExternalReporter()
        nodes = [
            {"type": "price_anchor", "content": "x"},
            {"type": "price_anchor", "content": "y"},
            {"type": "urgency", "content": "z"},
            {"type": "order_guide", "content": "w"},
        ]
        report = reporter.generate_quick_report(
            room_name="Test",
            collector_result={"is_live": True, "viewer_count": 500,
                              "host_speech_nodes": nodes},
            keyword_analysis={"total_comments": 0, "high_intent_count": 0,
                              "high_intent_ratio": 0,
                              "top_intent_keywords": [], "top_blocker_keywords": []},
            purchase_intent={"avg_intent_score": 0, "top_driver_keywords": []},
        )
        hs = report["host_speech"]
        assert hs["price_anchor_count"] == 2
        assert hs["urgency_count"] == 1
        assert hs["order_guide_count"] == 1
