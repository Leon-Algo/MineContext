# Findings & Decisions

## Requirements
- 基于 MineContext 做二次开发，不从零重写采集层。
- 默认继承 MineContext 的日常办公截图/行为采集能力。
- 重点增量能力是：去重、归并、结构化、信息分发。
- 产品定位偏“个人记忆库/信息资产处理层”。
- 本轮任务要完成：需求对齐、MineContext 项目准备、类似项目调研。

## Research Findings
- 当前项目目录为空，尚未拉取上游仓库。
- MineContext 上游仓库已确认：`https://github.com/volcengine/MineContext`。
- GitHub 页面显示该仓库当前约 `5.1k stars`、`379 forks`、`104 issues`，说明项目热度和外部反馈都不低。
- 仓库顶层已暴露出关键目录：`frontend/`、`src/`、`opencontext/`、`config/`、`examples/`。
- README 明确写到其能力链路包含 capture、processing、storage、LLM integration，并提到 `Context merging and deduplication`，说明上游已经意识到去重归并问题，但未必已经满足你的目标。
- README 给出的后端启动方式是 `uv run opencontext start`，默认调试端口是 `1733`。
- GitHub release 页面显示 `v0.1.8` 为 Latest；页面中可见近几个版本包括 `v0.1.7`（2025-12-25）、`v0.1.6`（2025-11-18）、`v0.1.5`（2025-11-14）。
- 本地已将当前目录初始化为 git 仓库，并接入 `upstream=https://github.com/volcengine/MineContext.git`，当前 `main` 跟踪 `upstream/main`。
- Python 依赖里同时包含 `fastapi`、`chromadb`、`qdrant-client`、`openai`、`mss`、`imagehash`、`playwright`，说明它既有服务端 API，也有向量检索、多模态处理和截图采集能力。
- 实际代码结构确认了几个关键模块：
  - `opencontext/context_capture/`：采集层
  - `opencontext/context_processing/processor/`：原始内容理解层
  - `opencontext/context_processing/merger/`：上下文合并层
  - `opencontext/storage/`：统一存储层
  - `opencontext/tools/`：检索与工具调用层
- `ContextProcessorManager` 会按 `ContextSource` 路由到不同 processor：截图走 `screenshot_processor`，本地文件 / vault / web_link 走 `document_processor`。
- `ScreenshotProcessor` 已做第一层“低层去重”：
  - 对截图算 `pHash`
  - 通过 `similarity_hash_threshold` 判断是否是近似重复图像
  - 重复图默认直接丢弃或删除
- `ContextMerger` 已做第二层“语义合并”：
  - 按 `context_type` 找候选
  - 先做向量召回
  - 再根据 type-aware merge strategy 判断能否合并
  - 还保留 legacy 的 associative merge / similarity merge
- 这意味着 MineContext 已经覆盖“图像级去重”和“context 级合并”，但还没有天然等同于“个人信息资产层”。
- 实际接线方式确认：
  - `ComponentInitializer` 负责把 capture / processor / consumption 组件串起来
  - `screenshot_processor`、`document_processor` 默认可以初始化
  - `context_merger` 只有在 `processing.context_merger.enabled=true` 时才会启用
- 默认配置里 `processing.context_merger.enabled: false`，说明“全局 context merger / 周期压缩”默认并不参与主链路。
- 但 `ScreenshotProcessor` 内部有自己的一套 LLM 批次归并：
  - 先对每张图做 VLM 提取
  - 再按 `context_type` 分组
  - 再用 `merging.screenshot_batch_merging` prompt 做批次归并
  - 再写入 `_processed_cache` 和向量存储
- 因此目前的上游链路更接近：
  - `screenshot capture`
  - `pHash 去重`
  - `VLM 提取多类 context`
  - `批次内 LLM 归并`
  - `向量库存储`
  而不是完整的“长期记忆资产编排层”。
- 检索消费层已经具备基础设施：
  - 针对 `activity / intent / semantic / procedural / state` 的 retrieval tools
  - 针对 `daily report / activities / tips / todos` 的 document retrieval tools
  这给后续做更高层资产 API 提供了落点。
- 邻近项目调研结果：
  - `Screenpipe` 官方定位是 local-first 的桌面历史系统，强调屏幕和音频采集、时间线、搜索、自动化脚本（pipes）
  - `ActivityWatch` 官方定位是 privacy-first、开源、自动时间追踪，更偏行为遥测，不偏语义理解
  - `Limitless` 官方定位是用 pendant + desktop app 捕获“seen / said / heard”，更偏全时记忆产品
  - `OpenViking` 被 MineContext README 直接定义为 agent 场景的 context database，偏下游基础设施
- 从产品分层看，比较合理的定位是：
  - `MineContext = capture + initial understanding`
  - `你的项目 = event/session/asset structuring`
  - `OpenViking / agent apps = downstream consumption`

## Technical Decisions
| Decision | Rationale |
|----------|-----------|
| 先研究上游再谈架构改造 | 二开必须先看上游能力、数据模型、入口点 |
| 不把截图去重当作核心创新点 | 上游已经在 ScreenshotProcessor 中做了第一层 pHash 去重 |
| 把增量价值聚焦到更高层的会话归并、任务归并、资产结构化 | 这才更符合“个人记忆库/信息资产处理层”的目标 |
| 暂不把 `context_merger` 直接视为最终答案 | 它更像现有 context 项粒度的合并器，不是资产编排器 |
| 后续最好新增一层独立的 asset pipeline，而不是只改 prompt | 你的目标需要稳定的数据结构，不只是更聪明的摘要 |

## Issues Encountered
| Issue | Resolution |
|-------|------------|
| 当前目录为空且非 git 仓库 | 直接在本地初始化规划文件，并准备拉取上游 |

## Resources
- planning-with-files skill: `/Users/leon/.codex/skills/planning-with-files/SKILL.md`
- MineContext GitHub: https://github.com/volcengine/MineContext
- MineContext Releases: https://github.com/volcengine/MineContext/releases
- MineContext architecture note: `/Users/leon/Documents/CodeProject/opencontext/src/architecture-overview.md`
- Screenshot processor: `/Users/leon/Documents/CodeProject/opencontext/opencontext/context_processing/processor/screenshot_processor.py`
- Context merger: `/Users/leon/Documents/CodeProject/opencontext/opencontext/context_processing/merger/context_merger.py`
- Component initializer: `/Users/leon/Documents/CodeProject/opencontext/opencontext/server/component_initializer.py`
- Retrieval tool definitions: `/Users/leon/Documents/CodeProject/opencontext/opencontext/tools/tool_definitions.py`
- Screenpipe docs: https://docs.screenpi.pe/introduction
- ActivityWatch site: https://activitywatch.net
- Limitless: https://www.limitless.ai/
- OpenViking GitHub: https://github.com/volcengine/OpenViking

## Visual/Browser Findings
- GitHub 仓库主页显示其定位是“proactive context-aware AI partner”，不是单纯截图工具。
- 仓库结构里同时存在桌面端和后端代码，说明它本身就是完整产品，不只是 SDK。
- README 的架构段落直接提到 deduplication / merging，但还需要拉本地代码确认实现深度和可扩展点。
- 本地代码确认：上游已具备 dedupe / merge 基础设施，但粒度偏“截图”和“context item”，还不是“工作会话 / 任务资产 / 可复用知识单元”。
- Screenpipe 官网文档强调 local-first、timeline、history search 和 pipes，说明它更接近“个人桌面数据管道”。
- ActivityWatch 官网强调 privacy-first automatic time-tracking，说明它更接近“行为记录基础设施”。
- Limitless 官网强调 seen / said / heard 全量捕获，说明它更接近“全时记忆产品”。
- OpenViking GitHub 描述其为 agent context database，说明它更接近“记忆消费和组织基础设施”。

---
*Update this file after every 2 view/browser/search operations*
*This prevents visual information from being lost*
