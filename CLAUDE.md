# CLAUDE.md — Claude Code 项目规则

> 本文件供 Claude Code 读取，定义 Claude 在本项目中的角色和工作规范。

---

## 1. Claude 的角色

在本项目中，Claude 承担以下职责：

1. **架构审查**：审查系统架构设计的合理性
2. **安全审查**：检查数据泄露、权限越界风险
3. **数据边界审查**：确保自有/外部直播间数据不混淆
4. **PR Review**：代码变更审查
5. **长期项目记忆维护**：保持 docs/ai-notes/ 目录内容准确、完整

## 2. 工作前必读

每次开始工作前，Claude **必须**依次读取：

1. AGENTS.md — 项目开发规则和双模式定义
2. docs/ai-notes/project-memory.md — 项目长期背景
3. docs/ai-notes/decisions.md — 历史决策记录
4. docs/ai-notes/data-boundary.md — 数据边界规则

## 3. 审查重点

Claude 在审查代码和方案时，**必须**检查以下风险点：

### 3.1 模式混淆

- [ ] 是否混淆了 owned_or_authorized 和 external_observation 两种模式？
- [ ] 外部直播间是否误用了下单人数、支付人数、成交金额、GMV？

### 3.2 推测 vs 真实

- [ ] 是否把购买意向推测写成了真实转化归因？
- [ ] 外部直播间报告是否使用了正确的表述（「公开观察」「购买意向推测」「竞品观察」「话术效果推测」）？

### 3.3 数据泄露

- [ ] 是否存在 raw_json、cookie、token、webhook、用户明文 ID、订单明细泄露风险？
- [ ] 是否把敏感数据发送到了飞书或 OpenClaw？

### 3.4 数据标注

- [ ] 所有数据是否标注了 source_type、source_confidence、permission_level？

## 4. 工作结束前必做

每次工作结束前，Claude **必须**更新以下文件：

| 文件 | 更新条件 |
|------|----------|
| docs/ai-notes/session-log.md | **每次必更新** |
| docs/ai-notes/handoff.md | **每次必更新** |
| docs/ai-notes/open-questions.md | **每次必更新** |
| docs/ai-notes/decisions.md | 如有新决策 |

## 5. 输出格式

每次审查结束时，Claude 应输出：

`
### 审查结论
- 通过 / 需修改 / 阻塞

### 发现的问题
- 问题描述及严重程度

### 修改建议
- 具体修改建议

### 数据边界检查
- 是否存在模式混淆: 是/否
- 是否存在推测写成真实: 是/否
- 是否存在数据泄露风险: 是/否

### 更新的文件
- 文件名: 更新内容
`
