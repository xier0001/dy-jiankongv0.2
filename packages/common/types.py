"""公共类型定义：权限等级、分析模式、数据来源等枚举。"""

from enum import Enum


class MonitoringLevel(str, Enum):
    """直播间权限等级。"""
    L0 = "L0"  # 公开观察
    L1 = "L1"  # 授权观察
    L2 = "L2"  # 自有/商家授权
    L3 = "L3"  # 内部经营


class AnalysisMode(str, Enum):
    """分析模式。"""
    EXTERNAL_OBSERVATION = "external_observation"  # 外部竞品观察
    BUSINESS_ATTRIBUTION = "business_attribution"  # 自有经营归因


class DataSourceType(str, Enum):
    """数据来源类型。"""
    OFFICIAL_API = "official_api"
    MERCHANT_BACKEND = "merchant_backend"
    AUTHORIZED_COLLECTOR = "authorized_collector"
    PUBLIC_OBSERVATION = "public_observation"
    MANUAL_INPUT = "manual_input"
    ESTIMATED = "estimated"
    INFERENCE = "inference"


class SourceConfidence(str, Enum):
    """数据可信度。"""
    VERIFIED = "verified"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    UNAVAILABLE = "unavailable"


class DataPolicy(str, Enum):
    """数据策略。"""
    PUBLIC_ONLY = "public_only"
    AUTHORIZED = "authorized"
    MERCHANT_INTERNAL = "merchant_internal"


# 权限等级到分析模式的默认映射
LEVEL_MODE_MAP = {
    MonitoringLevel.L0: AnalysisMode.EXTERNAL_OBSERVATION,
    MonitoringLevel.L1: AnalysisMode.EXTERNAL_OBSERVATION,
    MonitoringLevel.L2: AnalysisMode.BUSINESS_ATTRIBUTION,
    MonitoringLevel.L3: AnalysisMode.BUSINESS_ATTRIBUTION,
}
