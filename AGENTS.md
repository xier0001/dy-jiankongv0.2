# AGENTS.md — 项目 AI 开发规则

> 本文件供 Codex、Claude Code 及所有 AI coding agent 读取。
> 每次任务开始前**必须**先读取本文件和 docs/ai-notes/project-memory.md。

---

## 1. 项目目标

构建「抖音直播监控与经营分析系统」，支持：

- 自有/授权直播间的真实经营归因分析
- 外部观察直播间的公开竞品分析
- 数据通过飞书 / OpenClaw 输出摘要与告警

## 2. 双模式定义

| 模式 | 标识 | 用途 |
|------|------|------|
| 自有/授权直播间 | owned_or_authorized | 经营归因：订单、支付、商品点击、在线人数、关注、分享、点赞、主播画像、消费人群画像 |
| 外部观察直播间 | external_observation | 公开竞品观察：公开评论、公开在线趋势、关键词、主播话术、商品展示、购买意向推测 |

## 3. 不可违反的规则

### 3.1 数据安全

- **禁止**记录 cookie、token、webhook、secret 到任何文件或日志
- **禁止**将 raw_json、用户明文 ID、订单明细发送到飞书或 OpenClaw

### 3.2 外部直播间限制

- **禁止**输出真实下单人数、支付人数、支付订单数、成交金额、GMV
- **禁止**将推测结果写成真实成交或真实转化归因
- 报告**必须**使用以下表述：「公开观察」「购买意向推测」「竞品观察」「话术效果推测」

### 3.3 数据标注

所有数据**必须**标注：

- source_type：数据来源类型
- source_confidence：数据可信度
- permission_level：权限级别（owned_or_authorized 或 external_observation）

## 4. 开发流程

### 任务开始前

1. 读取 AGENTS.md（本文件）
2. 读取 docs/ai-notes/project-memory.md
3. 检查 docs/ai-notes/decisions.md 和 docs/ai-notes/data-boundary.md

### 任务进行中

- 修改前确认数据边界
- 不得违反第 3 节规则

### 任务结束后

- **必须**更新 docs/ai-notes/session-log.md
- 如有架构决策 → 更新 docs/ai-notes/decisions.md
- 如有未完成事项 → 更新 docs/ai-notes/handoff.md 和 docs/ai-notes/open-questions.md

## 5. 输出格式

每次任务结束时，输出：

`
### 修改文件列表
- file1.md: 修改原因
- file2.py: 修改原因

### 测试结果
- 测试项: 通过/失败

### 新增决策
- 决策内容

### 风险
- 风险描述

### 下一步建议
- 建议内容
`

## 6. 文件结构

`
docs/ai-notes/
├── README.md           # 目录说明
├── project-memory.md   # 项目长期背景
├── decisions.md        # 决策日志
├── session-log.md      # 任务日志
├── handoff.md          # 交接文档
├── open-questions.md   # 待确认问题
├── data-boundary.md    # 数据边界规则
└── prompt-templates.md # Prompt 模板
`
