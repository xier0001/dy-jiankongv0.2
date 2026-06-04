# AI 长记忆目录 (docs/ai-notes/)

> 本目录是项目的 AI 长记忆系统，供 Codex、Claude Code 及后续所有开发 agent 共享上下文。
> 每次任务开始前必须读取本目录中的相关文件，任务结束后必须更新对应文件。

## 目录结构

| 文件 | 用途 | 更新频率 |
|------|------|----------|
| README.md | 本文件，目录说明 | 低 |
| project-memory.md | 项目长期稳定背景：目标、双模式、核心边界、MVP 优先级 | 低 |
| decisions.md | 架构决策日志：记录每次重要决策的背景、内容、影响、风险 | 中 |
| session-log.md | 任务日志：记录每次开发任务的上下文、修改、测试、决策 | 高 |
| handoff.md | 交接文档：记录当前状态、已完成/未完成事项、阻塞问题 | 高 |
| open-questions.md | 待确认问题：记录需要人工确认的问题清单 | 中 |
| data-boundary.md | 数据边界规则：自有/外部直播间的数据权限和禁止项 | 低 |
| prompt-templates.md | Prompt 模板：给 Codex 和 Claude 的可复用任务模板 | 低 |

## 使用规范

### 读取规则

- **每次任务开始前**：读取 project-memory.md、decisions.md、data-boundary.md
- **接手他人工作时**：读取 handoff.md、session-log.md（最近 3 条）

### 更新规则

- **每次任务结束**：更新 session-log.md、handoff.md
- **有新决策时**：更新 decisions.md
- **有新问题时**：更新 open-questions.md
- **数据边界变化时**：更新 data-boundary.md

### 格式规范

- 所有文件使用 Markdown 格式
- 日期格式：YYYY-MM-DD
- 决策和日志按时间倒序排列（最新的在最前面）
- 不得在本目录中记录任何敏感信息（cookie、token、secret 等）
