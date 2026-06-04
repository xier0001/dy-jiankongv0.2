# Prompt 模板 (prompt-templates.md)

> 可复用的 Prompt 模板，供 Codex 和 Claude 在不同任务场景中使用。

---

## 1. Codex 实现任务模板

`
## 任务

[任务描述]

## 前置条件

请先读取以下文件：
- AGENTS.md
- docs/ai-notes/project-memory.md
- docs/ai-notes/decisions.md
- docs/ai-notes/data-boundary.md
- docs/ai-notes/handoff.md

## 约束

- 不得违反 AGENTS.md 第 3 节规则
- 外部直播间（external_observation）不得输出真实经营指标
- 所有数据必须标注 source_type、source_confidence、permission_level
- 不得记录 cookie、token、webhook、secret

## 期望输出

- 修改文件列表
- 测试结果
- 新增决策（如有）
- 风险
- 下一步建议

## 任务结束后

必须更新以下文件：
- docs/ai-notes/session-log.md
- docs/ai-notes/handoff.md
- docs/ai-notes/decisions.md（如有新决策）
- docs/ai-notes/open-questions.md（如有新问题）
`

---

## 2. Claude 审查任务模板

`
## 审查任务

[审查描述]

## 前置条件

请先读取以下文件：
- AGENTS.md
- CLAUDE.md
- docs/ai-notes/project-memory.md
- docs/ai-notes/decisions.md
- docs/ai-notes/data-boundary.md

## 审查重点

请检查以下内容：

### 模式混淆检查
- [ ] 是否混淆了 owned_or_authorized 和 external_observation？
- [ ] 外部直播间是否误用了下单人数、支付人数、成交金额、GMV？

### 推测 vs 真实检查
- [ ] 是否把购买意向推测写成了真实转化归因？
- [ ] 外部直播间报告是否使用了正确表述？

### 数据泄露检查
- [ ] 是否存在 raw_json、cookie、token、webhook、用户明文 ID、订单明细泄露风险？
- [ ] 是否把敏感数据发送到了飞书或 OpenClaw？

### 数据标注检查
- [ ] 所有数据是否标注了 source_type、source_confidence、permission_level？

## 期望输出

- 审查结论：通过 / 需修改 / 阻塞
- 发现的问题
- 修改建议
- 数据边界检查结果
- 更新的文件列表

## 审查结束后

必须更新以下文件：
- docs/ai-notes/session-log.md
- docs/ai-notes/handoff.md
- docs/ai-notes/open-questions.md
`

---

## 3. Codex 笔记更新任务模板

`
## 笔记更新任务

请根据以下信息更新 AI 笔记系统：

## 输入信息

- 任务标题：[标题]
- 任务目标：[目标]
- 修改内容：[内容]
- 修改文件：[文件列表]
- 测试结果：[结果]
- 新增决策：[决策]
- 风险：[风险]
- 下一步：[下一步]

## 更新要求

请更新以下文件：
1. docs/ai-notes/session-log.md — 追加新的日志记录
2. docs/ai-notes/handoff.md — 更新当前状态
3. docs/ai-notes/decisions.md — 如有新决策，追加决策记录
4. docs/ai-notes/open-questions.md — 如有新问题，追加问题记录

## 格式要求

- 日期格式：YYYY-MM-DD
- 日志按时间倒序排列
- 不得记录敏感信息
`

---

## 4. Claude 安全审查模板

`
## 安全审查任务

请对以下代码/方案进行安全审查：

## 审查范围

[代码/方案描述]

## 审查清单

### 数据安全
- [ ] 是否存在 cookie、token、webhook、secret 泄露？
- [ ] 是否存在用户明文 ID 泄露？
- [ ] 是否存在订单明细泄露？
- [ ] 是否存在 raw_json 外发到飞书/OpenClaw？

### 权限边界
- [ ] 外部直播间是否输出了真实经营指标？
- [ ] 推测结果是否被写成真实成交或转化归因？
- [ ] 是否绕过了平台权限获取数据？

### 输出安全
- [ ] 飞书输出是否只包含摘要、告警、脱敏报告？
- [ ] OpenClaw 输出是否只包含摘要、问答回复、脱敏分析？
- [ ] 外部直播间报告是否使用了正确表述？

## 期望输出

- 安全审查结论：安全 / 存在风险 / 阻塞
- 发现的安全问题（按严重程度排序）
- 修复建议
- 风险等级：高 / 中 / 低
