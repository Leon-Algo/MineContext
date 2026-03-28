# Task Plan: MineContext 二开需求对齐与项目准备

## Goal
围绕 MineContext 完成需求对齐、上游项目拉取、本地准备和同类项目调研，为后续做“个人记忆库/信息资产处理层”二开提供清晰输入。

## Current Phase
Phase 4

## Phases

### Phase 1: Requirements & Discovery
- [x] Understand user intent
- [x] Identify constraints and requirements
- [x] Document findings in findings.md
- **Status:** complete

### Phase 2: Project Preparation
- [x] Confirm MineContext upstream repository
- [x] Pull upstream project into current directory
- [x] Inspect stack, structure, and extension points
- **Status:** complete

### Phase 3: Similar Project Research
- [x] Research adjacent projects/products
- [x] Extract useful ideas and differentiators
- [x] Document findings in findings.md
- **Status:** complete

### Phase 4: Product Framing
- [x] Define MVP scope for memory-asset layer
- [x] Clarify dedupe, merge, and structuring pipeline
- [ ] Summarize open questions
- **Status:** in_progress

### Phase 5: Delivery
- [ ] Review notes and findings
- [ ] Present aligned requirements and next steps
- [ ] Deliver concise recommendation
- **Status:** pending

## Key Questions
1. MineContext 当前上游仓库、技术栈、可二开切入点分别是什么？
2. 对这个项目来说，最小可行价值闭环应该是什么？
3. 和同类自动记录/记忆系统相比，我们的差异化应该落在哪一层？

## Decisions Made
| Decision | Rationale |
|----------|-----------|
| 先把 MineContext 作为采集层，不急着重写 | 用户目标明确是“二次开发”而非从零做采集 |
| 产品定位先按“个人记忆库/信息资产处理层”讨论 | 这比通用日志工具更贴合用户目标 |
| 先完成需求对齐、仓库拉取、竞品调研，再收敛 MVP | 先明确边界，避免过早进入实现细节 |
| 当前目录直接接入 MineContext 上游历史，而不是单独克隆到子目录 | 这样更适合后续直接在当前仓库上做二开 |
| 二开的主战场放在“事件级/会话级/资产级结构化”，而不是截图采集本身 | 上游已覆盖截图采集与一部分去重归并 |

## Errors Encountered
| Error | Attempt | Resolution |
|-------|---------|------------|
| 当前目录不是 git 仓库 | 1 | 作为空目录继续初始化规划，并准备直接拉取上游项目 |

## Notes
- 优先确认 MineContext 的上游仓库真实性和维护状态
- 调研重点放在“自动采集后如何去噪和结构化”
- 结论要服务于 MVP，不做泛泛产品空谈
