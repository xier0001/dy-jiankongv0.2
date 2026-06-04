# 数据边界规则 (data-boundary.md)

> 本文件定义项目中数据的权限边界，是不可违反的核心规则。
> 所有 AI agent 在涉及数据处理时必须参照本文件。

---

## 1. 自有/授权直播间 (owned_or_authorized)

### 允许的数据

| 数据类型 | 说明 | 标注要求 |
|----------|------|----------|
| 订单数据 | 订单号、商品、金额、时间 | source_type: order_api |
| 支付数据 | 支付状态、支付金额、支付时间 | source_type: payment_api |
| 商品点击 | 商品点击次数、点击率 | source_type: analytics |
| 经营指标 | 转化率、客单价、复购率等 | source_type: computed |
| 官方聚合画像 | 主播画像、消费人群画像 | source_type: platform_official |
| 公开互动数据 | 关注、分享、点赞、评论 | source_type: public_api |
| 在线人数 | 实时在线人数 | source_type: public_api |

### 标注要求

所有数据记录必须包含：
- source_type：数据来源类型
- source_confidence：数据可信度（high / medium / low）
- permission_level：owned_or_authorized

---

## 2. 外部观察直播间 (external_observation)

### 允许的数据

| 数据类型 | 说明 | 标注要求 |
|----------|------|----------|
| 公开评论 | 直播间公屏评论 | source_type: public_comment |
| 公开在线趋势 | 在线人数变化趋势（非精确值） | source_type: public_trend |
| 主播话术 | 主播说的话（公开可听） | source_type: public_speech |
| 商品展示 | 主播展示的商品（公开可见） | source_type: public_display |
| 购买意向推测 | 基于评论的购买意向分析 | source_type: inference |
| 竞品直播表现 | 直播间的整体表现评估 | source_type: inference |

### 禁止的数据

| 数据类型 | 原因 |
|----------|------|
| 真实下单人数 | 无法获取，不可推测为真实值 |
| 真实支付人数 | 无法获取，不可推测为真实值 |
| 真实支付金额 | 无法获取，不可推测为真实值 |
| GMV | 无法获取，不可推测为真实值 |
| 真实销售转化归因 | 无法获取，不可推测为真实值 |

### 标注要求

所有数据记录必须包含：
- source_type：数据来源类型
- source_confidence：数据可信度（high / medium / low）
- permission_level：external_observation
- 推测类数据必须标注 source_type: inference，并使用「推测」「可能」「意向」等措辞

---

## 3. 全局禁止项

以下数据在**任何模式**下都禁止记录、传输或输出：

| 禁止项 | 说明 |
|--------|------|
| cookie | 登录凭证 |
| token | API 访问令牌 |
| webhook | Webhook URL 和密钥 |
| secret | 任何密钥信息 |
| 用户明文 ID | 用户的真实 ID（需脱敏） |
| 订单明细 | 具体订单的商品、金额、时间明细 |
| raw_json 外发 | 原始 JSON 数据不得发送到飞书/OpenClaw |
| 绕过平台权限 | 不得使用非法手段获取平台未授权数据 |

---

## 4. 输出层规则

### 飞书输出

- **允许**：摘要、告警、脱敏报告
- **禁止**：原始 JSON、cookie、token、webhook、用户明文 ID、订单明细

### OpenClaw 输出

- **允许**：摘要、问答回复、脱敏分析
- **禁止**：原始 JSON、cookie、token、webhook、用户明文 ID、订单明细

### 报告输出

- 自有/授权直播间报告：可包含真实经营指标
- 外部观察直播间报告：**必须**使用「公开观察」「购买意向推测」「竞品观察」「话术效果推测」等表述
- 外部观察直播间报告：**建议**附加免责声明「本报告基于公开观察数据，不代表真实成交情况」

---

## 5. 违规处理

如果发现以下情况，**必须立即阻止并记录**：

1. 外部直播间输出真实经营指标
2. 推测结果被写成真实成交或转化归因
3. 敏感数据被发送到飞书或 OpenClaw
4. 绕过平台权限获取数据
