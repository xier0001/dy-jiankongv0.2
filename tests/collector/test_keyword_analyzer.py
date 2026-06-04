"""Keyword analyzer tests."""

import pytest
from packages.analyzer.keyword_analyzer import KeywordAnalyzer


class TestKeywordAnalyzer:
    def test_analyze_empty_comments(self):
        analyzer = KeywordAnalyzer()
        result = analyzer.analyze_comments([])
        assert result["total_comments"] == 0
        assert result["high_intent_count"] == 0

    def test_analyze_high_intent_comments(self):
        analyzer = KeywordAnalyzer()
        comments = [
            {"content": "多少钱", "intent": "high_intent"},
            {"content": "怎么买", "intent": "high_intent"},
            {"content": "链接在哪", "intent": "high_intent"},
            {"content": "不错", "intent": "neutral"},
        ]
        result = analyzer.analyze_comments(comments)
        assert result["total_comments"] == 4
        assert result["high_intent_count"] == 3
        assert result["high_intent_ratio"] == 0.75

    def test_analyze_blocker_comments(self):
        analyzer = KeywordAnalyzer()
        comments = [
            {"content": "打不开链接", "intent": "blocker"},
            {"content": "没库存了", "intent": "blocker"},
            {"content": "好的", "intent": "neutral"},
        ]
        result = analyzer.analyze_comments(comments)
        assert result["blocker_count"] == 2

    def test_analyze_risk_keywords(self):
        analyzer = KeywordAnalyzer()
        comments = [
            {"content": "举报这个主播", "intent": "neutral"},
            {"content": "投诉假货", "intent": "neutral"},
        ]
        result = analyzer.analyze_comments(comments)
        assert result["risk_count"] >= 1

    def test_top_intent_keywords(self):
        analyzer = KeywordAnalyzer()
        comments = [
            {"content": "多少钱啊", "intent": "high_intent"},
            {"content": "多少钱呀", "intent": "high_intent"},
            {"content": "怎么买", "intent": "high_intent"},
        ]
        result = analyzer.analyze_comments(comments)
        top = result["top_intent_keywords"]
        assert len(top) > 0
        assert top[0][0] == "多少钱"
        assert top[0][1] == 2

    def test_time_windows(self):
        analyzer = KeywordAnalyzer()
        from datetime import datetime, timedelta
        base_time = datetime(2026, 6, 4, 20, 0, 0)
        comments = [
            {"content": "多少钱", "intent": "high_intent",
             "timestamp": (base_time + timedelta(minutes=i)).isoformat()}
            for i in range(25)
        ]
        windows = analyzer.extract_time_windows(comments, window_minutes=10)
        assert len(windows) >= 2
