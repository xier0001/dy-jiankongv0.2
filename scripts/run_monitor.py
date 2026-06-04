#!/usr/bin/env python3
"""Douyin live monitor CLI: external observation MVP."""

from __future__ import annotations

import argparse
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from packages.collector.mock_collector import MockCollector
from packages.analyzer.keyword_analyzer import KeywordAnalyzer
from packages.analyzer.purchase_intent import PurchaseIntentAnalyzer
from packages.reporter.external_reporter import ExternalReporter
from packages.notifier.feishu import FeishuNotifier
from packages.common.types import MonitoringLevel, AnalysisMode
from datetime import datetime


def observe(url: str, feishu_webhook: str | None = None, output_json: bool = False):
    print(f"[INFO] Observing: {url}")
    print(f"[INFO] Mode: external_observation (L0)")
    print("=" * 60)

    # 1. Collect
    print("\n[1/4] Collecting public data...")
    collector = MockCollector(seed=42)
    result = collector.collect(url)
    print(f"  Status: {'LIVE' if result.is_live else 'OFFLINE'}")
    print(f"  Viewers: {result.viewer_count}")
    print(f"  Comments: {len(result.comments)}")
    print(f"  Host speech: {len(result.host_speech_nodes)}")

    # 2. Keywords
    print("\n[2/4] Analyzing keywords...")
    kw_analyzer = KeywordAnalyzer()
    kw_result = kw_analyzer.analyze_comments(result.comments)
    print(f"  High-intent: {kw_result['high_intent_count']} ({kw_result['high_intent_ratio']:.1%})")
    print(f"  Blockers: {kw_result['blocker_count']}")
    top_intent = [kw for kw, _ in kw_result['top_intent_keywords'][:5]]
    top_block = [kw for kw, _ in kw_result['top_blocker_keywords'][:5]]
    print(f"  Intent words: {top_intent}")
    print(f"  Blocker words: {top_block}")

    # 3. Purchase intent
    print("\n[3/4] Calculating purchase intent...")
    intent_analyzer = PurchaseIntentAnalyzer(
        MonitoringLevel.L0, AnalysisMode.EXTERNAL_OBSERVATION
    )
    intent_metrics = {
        "high_intent_comment_growth": kw_result["high_intent_ratio"],
        "price_comment_growth": 0.3,
        "viewer_growth": 0.2,
        "host_order_guide_freq": sum(
            1 for n in result.host_speech_nodes if n.get("type") == "order_guide"
        ) / max(len(result.host_speech_nodes), 1),
        "product_repeat_freq": 0.1,
        "blocker_comment_growth": kw_result["blocker_ratio"],
    }
    intent_window = intent_analyzer.analyze_window(
        window_start=datetime.utcnow(),
        window_end=datetime.utcnow(),
        metrics=intent_metrics,
        driver_keywords=top_intent,
        blocker_keywords=top_block,
    )
    intent_report = intent_analyzer.generate_report([intent_window])
    print(f"  Intent score: {intent_report['avg_intent_score']:.2f}")
    print(f"  Judgment: {intent_window['intent_judgment']}")

    # 4. Report
    print("\n[4/4] Generating report...")
    reporter = ExternalReporter()
    collector_dict = {
        "is_live": result.is_live,
        "viewer_count": result.viewer_count,
        "like_count": result.like_count,
        "share_count": result.share_count,
        "follow_count": result.follow_count,
        "host_speech_nodes": result.host_speech_nodes,
    }
    report = reporter.generate_quick_report(
        room_name=result.room_name,
        collector_result=collector_dict,
        keyword_analysis=kw_result,
        purchase_intent=intent_report,
    )
    text_report = reporter.format_text_report(report)

    print("\n" + "=" * 60)
    print(text_report)
    print("=" * 60)

    if feishu_webhook:
        notifier = FeishuNotifier(feishu_webhook)
        notifier.send_report(text_report, report)
        print("\n[INFO] Sent to Feishu")
    else:
        print("\n[INFO] No Feishu webhook, skipped")

    if output_json:
        with open("report_output.json", "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print("[INFO] JSON report saved")

    return report


def main():
    parser = argparse.ArgumentParser(description="Douyin Live Monitor CLI")
    sub = parser.add_subparsers(dest="command")
    obs = sub.add_parser("observe", help="Observe a live room")
    obs.add_argument("--url", required=True, help="Live room URL")
    obs.add_argument("--feishu-webhook", help="Feishu webhook URL")
    obs.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()
    if args.command == "observe":
        observe(args.url, args.feishu_webhook, args.json)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
