"""Mock collector tests."""

import pytest
from packages.collector.mock_collector import MockCollector


class TestMockCollector:
    def test_collect_returns_result(self):
        collector = MockCollector(seed=42)
        result = collector.collect("https://live.douyin.com/123456")
        assert result.room_url == "https://live.douyin.com/123456"
        assert result.room_id == "123456"
        assert result.is_live is True
        assert result.viewer_count > 0
        assert len(result.comments) > 0

    def test_collect_annotations(self):
        collector = MockCollector(seed=42)
        result = collector.collect("https://live.douyin.com/123456")
        assert result.source_type == "public_observation"
        assert result.source_confidence == "medium"
        assert result.permission_level == "L0"

    def test_collect_batch(self):
        collector = MockCollector(seed=42)
        urls = ["https://live.douyin.com/111", "https://live.douyin.com/222"]
        results = collector.collect_batch(urls)
        assert len(results) == 2
        assert results[0].room_id == "111"
        assert results[1].room_id == "222"

    def test_comments_have_intent(self):
        collector = MockCollector(seed=42)
        result = collector.collect("https://live.douyin.com/123456")
        for comment in result.comments:
            assert "content" in comment
            assert "intent" in comment
            assert comment["intent"] in ("high_intent", "blocker", "neutral")

    def test_host_speech_nodes(self):
        collector = MockCollector(seed=42)
        result = collector.collect("https://live.douyin.com/123456")
        assert len(result.host_speech_nodes) > 0
        for node in result.host_speech_nodes:
            assert "type" in node
            assert "content" in node

    def test_deterministic_with_seed(self):
        c1 = MockCollector(seed=99)
        c2 = MockCollector(seed=99)
        r1 = c1.collect("https://live.douyin.com/abc")
        r2 = c2.collect("https://live.douyin.com/abc")
        assert r1.viewer_count == r2.viewer_count
        assert len(r1.comments) == len(r2.comments)
