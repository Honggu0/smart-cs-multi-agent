# Engineering Evaluation Harness v1

Phase 12 见 [RAG_RETRIEVAL.md](RAG_RETRIEVAL.md)：新增独立 retrieval-only CLI、指标、
20-doc/36-query 的 `rag-dev-v1` 候选集及人工 Gold 审核门禁。
真实 SDK/模型缺失，runtime blocked；Gold pending human review；当前仅有确定性原始检索，没有质量指标。
全套 261 项测试（260 通过、1 跳过），43 个历史 run + 5 个 retrieval/runtime artifact 完整性通过。
生产代码及 509 个历史 artifact 未变。审核入口：`datasets/rag-dev-v1/REVIEW.md`。

Phase 11 最新契约见 [EMBEDDING_PROVIDER.md](EMBEDDING_PROVIDER.md)：
`embedding-provider-v1` 有 3 项预期工程变化，6 个 regression run 保持全部 112 项先前观察。
全套 unittest 247 项（246 通过、1 项 opt-in 模型 smoke 跳过）；43 个 run 完整性通过，原有 414 个 artifact 文件未变。
真实 provider 已实现，但当前没有 sentence-transformers/torch，未运行真实语义模型或质量 benchmark。
源码范围和 SHA256 记录见 `runs/embedding-provider-validation-checks.json`。

Phase 10 最新契约见 [SESSION_ENTITIES.md](SESSION_ENTITIES.md)：`session-entities-v1`
冻结 15 个实体工程用例（11 项预期变化、4 项不变），另有 97 项前阶段观察保持不变。
全套 unittest 227 项通过；35 个 run 的 artifact integrity 验证通过，原有 321 个 artifact 文件未变。
新增用例以 `session-entities-before-v2` 为有效修改前基线；第一次采集的观测错误保留在 before-v1，不覆盖。
详细源码范围、SHA256 与验证记录见 `runs/session-entities-validation-checks.json`。

本目录独立于生产主链。测试调用真实 Agent / LangGraph 实现，仅以显式测试替身控制 LLM、检索和 Redis 边界。不会读取 `.env`，不会连接外部模型或服务，也不会修复生产 bug。

## 运行

在 `python-impl` 根目录使用已有项目环境：

```powershell
./venv/Scripts/python.exe -B -m unittest discover -s eval/tests -v
./venv/Scripts/python.exe -B -m eval.run --run-id baseline-v1
./venv/Scripts/python.exe -B -m eval.run --verify eval/runs/baseline-v1
```

`baseline-v1` 已存在时第二条命令必须拒绝执行。以后使用新的 run-id：

```powershell
./venv/Scripts/python.exe -B -m eval.run --run-id candidate-v2
./venv/Scripts/python.exe -B -m eval.run --run-id ticket-diagnostic-v2 --suite ticket
```

测试框架使用 Python 标准库 `unittest`，schema 使用生产环境已经具备的 Pydantic，不添加测试运行依赖。独立开发工具文件 `requirements-eval.txt` 只包含固定版本 Ruff，不引用或修改 `requirements.txt`：

```powershell
./venv/Scripts/python.exe -m pip install --no-deps -r requirements-eval.txt
./venv/Scripts/python.exe -m ruff check --config eval/ruff.toml eval
./venv/Scripts/python.exe -m ruff format --check --config eval/ruff.toml eval
```

## 行为标签与结果解释

- `KNOWN_BUG`：已确认错误行为，测试当前会复现它，未来应改变。
- `KNOWN_RISK`：已确认缺少安全或上下文边界。
- `REFERENCE_BEHAVIOR`：合法路径或参考行为；通过也不代表整个功能生产可用。
- 每个 case 有稳定 `case_id`、`expected_current_behavior`、`desired_future_behavior` 和 rationale。
- 测试绿色和 `current_behavior_matches=true` 只代表当前工程行为未漂移，绝不代表风险已经修复。
- 未来修复后，保留 `baseline-v1` 和原始 case 记录；使用新版本 fixture/contract 描述新的预期，不通过改动旧基线掩盖行为变化。

所有输入标记为 `synthetic_engineering_fixture`。这些是程序分支和故障注入材料，不是真实客服 Dataset。当前 23 个 case：Ticket 9、Compliance 5、Reranker 3、Memory 6。

## 隔离、复现和产物

- Agent / Graph 由 adapter 调用，FakeLLM 记录每次完整 Prompt、输出和显式故障；多余/缺少 LLM 调用均判为 harness error。
- Memory 使用真实 MemorySaver / ShortTermMemory。RecordingRedis 仅观察列表存取，StaticRetriever 只提供受控候选；不测试真实 TTL 或语义检索。
- 网络 guard 在 case 执行时阻断 Python socket DNS/连接。它是防误调用机制，不是操作系统级沙箱。
- 每个 run 独占目录，以 `mkdir(exist_ok=False)` 原子预留；已存在或未完成的 run 都不可重用。每个文件以 exclusive-create 模式写入。
- 代码 identity 是白名单源码的逐文件 SHA256 与规范化文件清单的聚合 SHA256，适用于当前没有 Git 的目录。
- 同时记录 harness SHA256、fixture SHA256、Python/OS/已安装包版本、测试边界和执行配置。
- 不读取/保存环境变量、`.env`、API key、provider URL、pip 配置。原始材料仅来自受控 fixture 与静态源码 Prompt。
- 已知注入异常记录类型、合成消息；未预期异常只记录类型，隐藏可能包含 secret 的异常文本。
- Agent 生成的 UUID、时间戳、trace duration 不要求字节相同；评分比较稳定的观察字段及严格 JSON 类型。生产源码、harness、fixture 在运行前后校验相同。
- `predictions.jsonl` 保存原始调用、状态、观察与 Agent 错误；`results.jsonl` 保存 case、匹配结果及 mismatch；`errors.jsonl` 包含 Agent 异常、harness error 和行为漂移。
- `manifest.json` 包含所有其他产物的 SHA256；`--verify` 校验产物完整性，不宣称具有数字签名或防手工篡改能力，也不要求候选代码和旧基线哈希相同。
- `status=completed` 表示全部当前行为匹配。`behavior_drift` / `harness_error` 返回非零退出码；错误不从统计分母删除。

## 真实模型质量评测：尚未实现

`--mode quality` 明确拒绝执行。没有业务标签数据、真实模型预测或 Recall/accuracy/F1/groundedness 指标。工程 `scores.json` 只有匹配与风险分类计数，`model_quality_metrics=null`。

下一步可独立添加审核后的 Router、RAG、Compliance、Memory、E2E 业务 Dataset、质量 adapter 和 metric；不能复用这些合成故障 case 来声称业务准确率。

本阶段也未评测真实 Redis TTL、外部 MCP、FastAPI transport、Jaeger 或真实 action authorization。原项目 attribution / LICENSE 不变。

## Phase 2：Ticket fail-closed 的独立变更契约

原 `fault_cases.jsonl` 与 `baseline-v1` 保持原样。新增 `contracts/ticket-fail-closed-v1.json` 单独声明五个预期变更及合法路径的状态契约；不通过修改旧 fixture 让候选代码匹配旧 baseline。

```powershell
./venv/Scripts/python.exe -B -m eval.run --run-id ticket-fail-closed-v1 --comparison-contract eval/contracts/ticket-fail-closed-v1.json
./venv/Scripts/python.exe -B -m eval.run --verify eval/runs/ticket-fail-closed-v1
```

比较模式先校验旧 baseline 产物、源码 identity 和未改变的 fixture SHA256，仅允许 TicketHandler 的生产文件变化。原始 `current_behavior_matches` 与 mismatch 仍然保留；`behavior_diff.json` 额外区分 `intentional_behavior_change`、`unexpected_regression` 和 `unchanged`。只有符合 after-contract 且未改变其他冻结观察字段的声明变更才被认可；任何额外写入、状态错误、额外 LLM 调用或依赖错误都会失败。无比较契约时，旧 oracle 的 drift 仍返回非零退出码。

本次 Action schema 对 create 要求非空 summary/details，保留 general/medium 默认值；query 必须有非空且无空白/控制字符的 ticket_id；update 不支持。类型错误、额外字段、重复 JSON 字段均拒绝。没有 structured repair，每次仍只调用一次模型。依赖异常继续抛出，不返回伪成功。

`ticket_action_result` 是 Agent 直接返回的结构化元数据；为了本阶段不改 Supervisor/AgentState/API，它不会持久化到现有 Graph schema 或出现在 ChatResponse 中。用户可读失败消息继续通过原字符串 sub_result 传递，未经本阶段修改的 Compliance 仍可能拦截它。合法 action 的校验不代表 ownership/authorization/eligibility/idempotency/risk/approval 已实现。

## Ticket Ownership 阶段

`contracts/ticket-ownership-v1.json` 以冻结的 `ticket-fail-closed-v1` 作为本轮 before，仅声明 cross-user query 的拒绝为 intentional change，其余 22 个原 case 保持。原始 fixture、baseline 和 Phase 2 契约不变；compare loader 会校验冻结 run 的原 case 和该 run 的 after-contract，以支持逐阶段比较。原 baseline 的历史 mismatch 仍保存在结果中，不等于本轮 regression。

```powershell
./venv/Scripts/python.exe -B -m eval.run --run-id ticket-ownership-v1 --comparison-contract eval/contracts/ticket-ownership-v1.json
./venv/Scripts/python.exe -B -m eval.run --verify eval/runs/ticket-ownership-v1
```

Store 的 query 必须传 requesting_user_id。记录存在且 owner 精确相等才返回内容，否则 forbidden，拒绝结果没有 ticket payload；未知编号为独立 not_found。两者有意区分，本阶段没有实现 anti-enumeration。Query 是只读，所有新测试均验证零 create/update 调用。新增 unknown-ticket coverage 在 `test_ticket_ownership.py`，未篡改旧 fixture。

此处 identity 仍来自当前 State，API 的 user_id 依然由客户端提供，匿名身份也可能共享。本轮未实现身份认证、防 user_id 冒充、RBAC、会话绑定、幂等、数据库持久化、MCP 或完整业务 Action Guardrail。安全保证适用于可信 current_user_id 上下文；仅知道 ticket_id 的不同 owner 无法取得记录，但伪造 owner 身份需要后续认证边界解决。

## Compliance Structured Decision 阶段

`contracts/compliance-fail-closed-v1.json` 以冻结的 `ticket-ownership-v1` 为 before，只声明 non_json、empty_json、string_false、empty_business_content 四项 intentional change；其余 19 项观察保持不变。所有旧 run、Prompt 和原始 fault fixtures 保留。Memory adapter 的旧语义响应缺少 violations，现在会被拒绝，但本轮冻结的 Memory 观察字段仍保持；原始 Graph 返回文本的差异保存在 raw，不代表 Memory 模块被修改。

```powershell
./venv/Scripts/python.exe -B -m eval.run --run-id compliance-fail-closed-v1 --comparison-contract eval/contracts/compliance-fail-closed-v1.json
./venv/Scripts/python.exe -B -m eval.run --verify eval/runs/compliance-fail-closed-v1
```

Decision 的 passed 必须为严格 bool，risk_level 必须属于 low/medium/high/critical，violations 必填且为 list。为保留原 Prompt 的语义，允许字符串违规项，或包含 type/message/可选 policy_id 的严格对象；顶层和违规对象均 extra=forbid。suggestions 可省略（默认空列表），提供时必须为字符串列表。重复 JSON 字段也拒绝。有效 passed=True 且规则通过才可放行；有效 passed=False 为 blocked。格式/类型/缺失字段错误为 invalid_decision、passed=False、risk_level=null，不伪装成 low-risk success 或业务违规。空白/无业务内容为 not_evaluated、passed=False、不调用 LLM。未判定结果不携带业务字符串；旧 final_response 也清空。无 repair/retry：语义审查一次 LLM 调用，真实依赖异常直接传播。

新 `test_compliance_validation.py` 单独覆盖 schema 边界、合法 true/false、结构化违规项、依赖错误、规则优先级和真实 Graph 的拒绝路径。旧 Ticket Graph 测试保留原模型输出脚本，其缺少 violations 的 Compliance 输出现被拒绝，断言按本轮契约更新；没有修改 fixture 来制造放行。

本轮只保证决策格式边界，不评估模型判断质量、precision/recall 或业务政策覆盖。原 Supervisor 仍把所有拒绝描述为敏感内容并声称已转人工/生成工单，实际未实现人工转交；未改其话术。Content Compliance 也不是写操作授权，Ticket 写入可能早于最终内容审查。状态存于 sub_results.compliance，可随现有 Graph 传递；当前 API 未增加结构化 status 字段。非字符串业务结果仍不纳入当前审查范围，未经认证的 user_id 风险亦未解决。

## Reranker 输出验证阶段

`contracts/reranker-validation-v1.json` 以冻结的 `compliance-fail-closed-v1` 为 before，只声明 negative_index、duplicate_index、exceeds_top_n 三项 intentional change。其余 20 项冻结观察值保持；没有改旧 run、fixture、Embedding、Retriever、Rewrite、生成逻辑、Prompt 或 TopK/TopN 默认配置。

```powershell
./venv/Scripts/python.exe -B -m eval.run --run-id reranker-validation-v1 --comparison-contract eval/contracts/reranker-validation-v1.json
./venv/Scripts/python.exe -B -m eval.run --verify eval/runs/reranker-validation-v1
```

采用 best-effort comma-token validation：strip 每个 token，只接受带可选正负号的 ASCII 整数字符串，拒绝非整数、负值和越界；有效 index 稳定去重，保留第一次出现顺序，最后截断到 TopN。格式整体损坏时仍可能有可用的单个 token，例如 `[0,1,2]` 只保留独立合法 token `1`，不会将其当作 JSON 或猜测其他索引。没有合法 index 时，确定性回退到 Retriever 原排名的前 TopN 个候选；fallback_used=true。空候选或 TopN=0 直接返回空列表，LLM 调用为零，fallback_used=false。负数或非整数 TopN 是调用参数错误，在调用 LLM 前抛出；不改原默认值。依赖异常继续传播，不伪装成格式 fallback，无第二次 LLM 调用。

生产 rerank 返回类型仍为 list[dict]。新增可选 selection_observer 回调接收每次调用自己的不可变元数据：selected_indices、invalid_indices、invalid_tokens、duplicate_count、fallback_used、candidate_count、selected_count；不使用共享 last_result，不改 AgentState。Eval adapter 将选中 doc_ids、数量、fallback 和元数据保存到 predictions/raw。

新增测试覆盖指定的十类输入、部分损坏、稳定顺序、实际下标访问、去重后截断、空候选、零限制、参数错误、依赖异常、并发元数据隔离和真实 RAG process 的 fallback 生成上下文。组合测试遍历有限合成 token 空间验证边界；这不是召回或排名质量评测。索引去重只避免重复选择同一候选位置，Retriever 本身若返回重复内容仍属后续独立问题。本阶段不声称 Recall、MRR 或 Answer Accuracy 提升。

## IntentRouter 独立 Structured Output 阶段

历史 run 没有 IntentRouter component case。本阶段先在生产修改之前实测 41 个合成工程输入，首次冻结为 `intent-router-component-before-v1`；其源码 identity 是 Reranker 阶段完成后的代码。这不是补造 baseline-v1 的历史数据。新 `fixtures/intent_contract_cases.jsonl` 的 expected_current_behavior 来自这次真实执行，包含旧 parse fallback、弱类型接受及真实 ValueError/AttributeError；不会将旧错误描述为正确设计。41 个 case 包括 7 个合法结果、33 个非法输出和 1 个依赖异常。

```powershell
./venv/Scripts/python.exe -B -m eval.run --run-id intent-router-validation-v1 --suite intent --fixture eval/fixtures/intent_contract_cases.jsonl --comparison-contract eval/contracts/intent-router-validation-v1.json
./venv/Scripts/python.exe -B -m eval.run --run-id intent-router-main-regression-v1 --comparison-contract eval/contracts/intent-router-main-regression-v1.json
./venv/Scripts/python.exe -B -m eval.run --verify eval/runs/intent-router-validation-v1
```

新 IntentResult 是 strict Pydantic：所有业务字段必填，primary 仅当前 IntentCategory 六种值，secondary 为非空字符串，confidence 仅有限 Python float 且在 [0,1]。明确拒绝 int 0/1（JSON 0.0/1.0 合法），不将 bool/string 转数值。entities 仅 dict[str,str|int|float|bool]，禁止 null、嵌套 list/dict 和非有限浮点；suggested_agent 限 knowledge_rag/ticket_handler/compliance_checker。额外字段和重复 JSON key 拒绝。继续使用 stdlib JSON + object_pairs_hook 的既有重复字段检测模式，不改分类 Prompt。

classify 返回 IntentDecision：success 携带合法 IntentResult；invalid_decision 不携带 Result，suggested_agent=None。validation_errors 只包含字段位置/错误码，不回显不可信值。process 保留合法字段并增加状态；非法输出清空 intent 为 None，避免沿用旧 route。没有 retry、confidence gate、clarification 或 Graph Integration；依赖异常原样传播。Graph/Supervisor 生产文件保持原样，测试验证 IntentRouter 不被 Graph 执行。

Intent component after run 与本阶段实测 before 可比：33 项预期改变、8 项原字段/依赖行为保持；旧代码没有 typed status，before 不伪造 success，after 新增状态作为显式 contract 检查。主链另用 reranker-validation-v1 比较全部 23 个原 case，均应 unchanged。首次冻结内容、独立 component 比较和历史主链回归分别记录；没有扩大或篡改旧 fault fixtures。

尚未解决：IntentRouter 不在主 Graph；Supervisor 仍自行直接路由；没有真实 Intent Dataset、confidence calibration、多意图规划或 clarification branch。实体 scalar schema 较泛，不能证明订单身份或金额业务约束。None route 只在独立 component 中表达失败，未来接入必须显式处理，不能直接沿用 Supervisor 的默认路由函数。没有测量 Intent Accuracy、Routing Accuracy、Entity F1 或 Confidence Calibration。

## IntentRouter Graph Integration 阶段

本阶段先在 Supervisor 生产改动前，用真实旧 Graph 实测并冻结 9 个新工程 case 为 `intent-router-integration-before-v1`。after run 为 `intent-router-integration-v1`，只比较 Graph integration contract；独立 Intent contract 保持，另生成 component regression run，不能将两种计数当作 routing accuracy。主链原 23 个 case 单独生成 `intent-router-integration-regression-v1`。

```powershell
./venv/Scripts/python.exe -B -m eval.run --run-id intent-router-integration-v1 --suite integration --fixture eval/fixtures/intent_integration_cases.jsonl --comparison-contract eval/contracts/intent-router-integration-v1.json
./venv/Scripts/python.exe -B -m eval.run --run-id intent-router-integration-regression-v1 --comparison-contract eval/contracts/intent-router-integration-regression-v1.json
./venv/Scripts/python.exe -B -m eval.run --run-id intent-router-component-regression-v1 --suite intent --fixture eval/fixtures/intent_contract_cases.jsonl --comparison-contract eval/contracts/intent-router-component-regression-v1.json
```

新拓扑：START → intent_router → intent_gate；合法结果 → supervisor_route → 原业务/Compliance/Synthesize 链；非法结果 → deterministic clarification → END。Gate 不调用模型。每轮先清空旧 route_target、intent_result、Supervisor route、sub_results 和 final_response，保留 checkpoint messages；trace_steps 记录本轮节点序列。intent_result 存放严格 IntentDecision 的 status/result/validation_errors；route_target 是最终执行目标，intent 仅保留 legacy route alias。Intent metadata 不进入业务 sub_results，避免未经审查的实体被拼入最终回复。confidence 保留在结构化 state 和 Eval、提供给 Supervisor，不使用阈值，也不在 trace detail 保存实体或完整用户内容。

Supervisor 的输入改为已验证 IntentResult、工作记忆和必要会话背景，模型确认或覆盖一个建议 route，Python enforce whitelist。既有非法 Supervisor 输出 → knowledge_rag 的确定性 fallback 保留，supervisor_route 和 supervisor_fallback_used 在 Eval 显式记录；此 fallback 仅在当前 Intent 合法后可能执行。clarification 使用固定文本并直接 END，不执行业务/Compliance，不标记 compliance success，不声称已处理或已转人工。依赖异常继续传播。

Memory 的原冻结字段保持：消息合并、Supervisor 历史、业务 Agent 只看最新消息、Redis 不 hydrate 和 fallback TTL。新增节点序列/调用数首次观测，不与历史字段混淆：正常每轮新增一个 Intent LLM 调用，两个非 LLM 节点 intent_router/intent_gate 在 trace 中出现；invalid 分支只调用一次 Intent。Memory adapter 及旧 Graph 测试保留原业务/Compliance输出，只前置新 Intent 协议响应并修正调用切片。旧 fixture、契约、run 均不覆盖。

Integration Eval 记录 intent status/fields/suggested_agent、原 Supervisor 输出与 fallback、最终 route_target、节点顺序、clarification、side-effect count、模型调用数和 Compliance 状态；额外测试覆盖 33 种非法 Intent 均不执行 Supervisor/业务、仅传新消息的真实 checkpoint stale-route 清理、结构化 Supervisor 输入、Gate 防旁路和依赖异常。direct compliance 仍只审查已有业务字符串；本轮入口清空旧输出后，该路径无业务内容时仍 not_evaluated、passed=False，原 Synthesize 拒绝话术的虚假人工/工单声明未修复。

剩余边界：无真实 Intent Accuracy Dataset、confidence 未 calibration、Supervisor 单路由、无 multi-intent/Planner/re-plan；clarification 只是固定模板；entities 未成为业务 Agent 的统一上下文，Redis hydration 未实现。当前没有任何 routing accuracy 提升结论。

### API 接入兼容验证与最终 v2

Graph-only 的三个 v1 after run 已冻结，不覆盖。接口检查随后发现 clarification 的 legacy intent=None 与 REST ChatResponse.intent:str 不兼容，并且 SSE 首节点/节点映射仍为旧拓扑。因此只增加 api/main.py 的最小接入适配：API 显示 unknown，Graph route_target 仍为 None；SSE 展示实际 Intent/Gate/Clarification 节点，最终业务路由读取 route_target。没有改变 Redis 写入或其他业务逻辑。v1 不能作为此接口适配的验证证据。

最终生产 identity 包含 supervisor.py 和 api/main.py 两个变更，使用新的 v2 contracts/run；观察契约与 v1 相同，仅放行必要的 API 文件变更。新增 API handler 测试通过真实 Graph 执行，验证 REST clarification 可序列化、SSE 正确节点序列和正常业务响应兼容。导入时禁用 dotenv，用 fake memory/model/retrieval 隔离外部服务，不测试真实 Redis 或 HTTP 服务部署。

```powershell
./venv/Scripts/python.exe -B -m eval.run --run-id intent-router-integration-v2 --suite integration --fixture eval/fixtures/intent_integration_cases.jsonl --comparison-contract eval/contracts/intent-router-integration-v2.json
./venv/Scripts/python.exe -B -m eval.run --run-id intent-router-integration-regression-v2 --comparison-contract eval/contracts/intent-router-integration-regression-v2.json
./venv/Scripts/python.exe -B -m eval.run --run-id intent-router-component-regression-v2 --suite intent --fixture eval/fixtures/intent_contract_cases.jsonl --comparison-contract eval/contracts/intent-router-component-regression-v2.json
```

## Supervisor Execution Policy 阶段

修改前审计：Phase 7 Supervisor 已收到完整严格 IntentResult，并以它为主要结构化依据，不能断言模型仍主要依赖原始消息；但它同时收到全部 messages/工作记忆，可自由返回与 suggested_agent 不同的白名单 Agent。冻结 case 已验证 ticket_handler 建议被覆盖为 knowledge_rag，没有确定性 policy reason。合法 Intent 后 Supervisor 增加一次 LLM 调用；非法 Intent Gate 后为零。无其他需要 LLM 的实际执行 policy；移除调用保持正常三条路由，但自由 override 和无效 Supervisor 输出 fallback 有意改变。

生产只修改 agents/supervisor.py，保留 Graph 拓扑和 constructor 兼容参数。route_decision 不读取 raw message 或重新分类，不调用 LLM；从当前 schema-valid IntentDecision 创建 strict/frozen/extra-forbid RouteDecision：route_target 白名单、source=intent_router、override_used 严格 bool 且只能 False、reason_code=validated_intent_route。每个字段必填。不实现 override rule、confidence threshold 或 availability check。工作记忆 last_intent 更新保持。旧 supervisor_route 表示原始模型输出，本阶段为 None；fallback flag=False。业务分发再次校验 RouteDecision 与当前 Intent 建议及 route_target 一致。每轮清空 route_decision，非法意图也清空；metadata 不拼进业务回复。Synthesize 和 direct Compliance 历史问题保留。

在生产改动之前，新增 policy suite 的 9 项合成输入经真实 Graph 执行并冻结为 supervisor-policy-before-v1，生产 SHA256 与 Phase 7 最终代码一致。fixture 的 expected_current_behavior 来自实际运行，不补造 baseline-v1；新 fixture 与原 integration fixture 输入一致，原 fixtures/fake_llm.py、历史数据和 run 不修改。graph_calls.py 用真实 Agent/process/Supervisor 方法边界统计实际 FakeLLM 调用差值；所有 role count 之和必须等于总调用数，不根据预期脚本伪造。Adapter 的脚本只删除已不存在的 Supervisor 输出，冲突后由合法建议选择业务脚本，原 ticket proposal 和业务/Compliance 输出保持。

```powershell
./venv/Scripts/python.exe -B -m eval.run --run-id supervisor-policy-v1 --suite policy --fixture eval/fixtures/supervisor_policy_cases.jsonl --comparison-contract eval/contracts/supervisor-policy-v1.json
./venv/Scripts/python.exe -B -m eval.run --run-id supervisor-policy-integration-v1 --suite integration --fixture eval/fixtures/intent_integration_cases.jsonl --comparison-contract eval/contracts/supervisor-policy-integration-v1.json
./venv/Scripts/python.exe -B -m eval.run --run-id supervisor-policy-regression-v1 --comparison-contract eval/contracts/supervisor-policy-regression-v1.json
./venv/Scripts/python.exe -B -m eval.run --run-id supervisor-policy-component-regression-v1 --suite intent --fixture eval/fixtures/intent_contract_cases.jsonl --comparison-contract eval/contracts/supervisor-policy-component-regression-v1.json
```

正常每请求调用数（intent/supervisor/business/compliance）：Knowledge 1/1/3/1 → 1/0/3/1；Ticket 1/1/1/1 → 1/0/1/1；direct Compliance 1/1/0/0 → 1/0/0/0。invalid Intent 1/0/0/0 保持。旧 Supervisor conflict/fallback case 现在执行 Ticket 建议，业务调用数随实际路径有意变化，不能归结为正常请求只减少一次调用。

Memory 五项 Graph case 有预期 observation drift：supervisor_sees_first_turn 原定义检查 Supervisor **LLM Prompt**，模型调用移除后为 False；新 supervisor_context_has_first_turn 根据捕获的真实节点输入仍为 True。这不是丢失 checkpoint 历史，也不伪造旧字段保持。每轮总模型调用减少一，节点序列、消息合并、业务 latest-only、Redis 未读取及 TTL fallback 行为保持。其它原 18 项观察和独立 41 项 Intent component 契约保持。新 contracts 明确区分 intentional_behavior_change/unchanged/unexpected_regression。

额外测试覆盖三条路由、0/0.5/1 confidence、原始消息/旧 context/模拟旧模型输出冲突、真实无 LLM 调用、非法输入不更新 working memory、RouteDecision 缺失/类型/额外字段/伪造 override，以及最终 dispatch 不允许 route 与 Intent 不一致。没有真实 Intent quality Dataset 或 calibration，不报告 Accuracy、token 或 latency 改善；模型误分类仍可能选错合法 Agent。单路由、无 multi-intent/Planner、entities 未驱动业务 policy、route availability 未检测，均为剩余限制。

## Redis Session Context Hydration 阶段

修改前真实链：REST/SSE 在 Graph 前 add_message(user)，Graph 完成后 add_message(assistant)；get_history 仅在 history API 和未被主链调用的 get_context_window 使用。MemorySaver 按 thread_id 用 add_messages 合并 Graph messages；IntentRouter/TicketHandler/KnowledgeRAG 只读最后一条，WorkingMemory 实际只保存 last_intent。Redis max_turns 限的是消息条数而非完整轮数，每次写入刷新 TTL；fallback 限长但不执行 TTL，重启丢失。不存在 active order/ticket 或 summary 自动恢复。

新链 START → hydrate_context → intent_router → intent_gate → deterministic Supervisor → 原业务/Compliance/Synthesize。生产改动限制于新 memory/context.py、short_term.py 的消息 receipt 和 structured bounded API、Supervisor 接入节点、三个 Agent 输入适配和 REST/SSE receipt/trace 适配。Policy、Intent taxonomy、Ticket action/ownership、Compliance、Embedding、Reranker、检索配置、生成、MCP 和 Planner 不改变。

Redis/fallback 是 conversational context 来源；checkpointer 负责 workflow continuity，其 messages 不复制进 session_context 或业务 reasoning prompt；WorkingMemory 仍保存结构化 runtime facts，不复制聊天历史。未提供 ShortTermMemory 或 session_id 时 source=none、recent_messages=[]，不回退到 checkpoint 历史猜实体。现有 API 提供真实 ShortTermMemory；direct Graph caller 应显式提供该依赖。

add_message 保持写入顺序并返回新 UUID message_id，REST/SSE 将当前 user 写入 receipt 放进 current_message_id。Hydration 根据同一 session 的精确 receipt 截取其前方历史，排除当前及其后方记录，然后才做 budget；不按文本去重。连续相同 user 内容和无 ID 的旧历史均保留。receipt 在节点输出清空，防止 checkpoint 下一轮沿用。自行先持久化当前请求的 Graph caller 必须传 receipt；没有 receipt 时不猜测哪条是当前请求。本阶段不实现 session 内并发事务、请求序列化或写入幂等性。

get_session_context 是 get_context_window 的 structured 等价接口，内部仍只 get_history 一次；默认读取最多现有 max_turns=20 条，history budget 默认 4000，可由 create_supervisor_graph(context_max_tokens=...) 配置。先从最新记录向前选择连续 suffix，遇到超预算记录就停止，最后恢复 old→new 顺序。不跳过超长最新消息去选更老消息，不加入 summary。估算保留 len(serialized_evidence_line)//2 的粗略方法，预算只约束历史证据，不包含固定 Prompt、当前请求或整个上下文；不是实际 tokenizer token 上限。context_truncated 表示本次 budget 过滤，不表示 Redis 已淘汰的历史条数。

session_context 包含 session_id/recent_messages/source/history_count/context_available/context_truncated/current_turn_trimmed/max_tokens/estimated_tokens。消息只接受 user/assistant 和严格字符串，兼容旧 timestamp、无 message_id 行；非法行跳过，额外消息字段忽略，顶层 context extra=forbid。Prompt 渲染前再次校验 session_id 匹配。历史通过独立 Recent conversation 区段传入，标为不可信 conversation evidence，而不是系统指令或真实业务事实；当前请求单独输入。Intent 和 Ticket 分析使用该证据，RAG 仅 rewrite 输入获得它，检索查询仍使用 rewrite 输出，generation 原样。

在生产修改前实测冻结 15 项为 memory-hydration-before-v1，包含 Redis marker/current dedup/Ticket follow-up/RAG/Intent/session 隔离/无历史/fallback/同文本/checkpoint 重复/budget/零 budget/无 receipt/旧 context 清理。before 的无 hydration 是已确认 gap，matches 不表示正确设计。首轮 before visibility 字段使用全文 marker 搜索，因此同文本 case 中当前文本会造成“history visible”假阳性；原记录不覆盖，新 adapter 单独检查 Recent conversation 区段，新增 business_context_marker_occurrences。验证记录从 before 保存的原始 Prompt 区段计算严格 visibility，全都为 false，不将当前文本误当历史证据。

```powershell
./venv/Scripts/python.exe -B -m eval.run --run-id memory-hydration-v1 --suite hydration --fixture eval/fixtures/memory_hydration_cases.jsonl --comparison-contract eval/contracts/memory-hydration-v1.json
./venv/Scripts/python.exe -B -m eval.run --run-id memory-hydration-regression-v1 --comparison-contract eval/contracts/memory-hydration-regression-v1.json
./venv/Scripts/python.exe -B -m eval.run --run-id memory-hydration-integration-regression-v1 --suite integration --fixture eval/fixtures/intent_integration_cases.jsonl --comparison-contract eval/contracts/memory-hydration-integration-regression-v1.json
./venv/Scripts/python.exe -B -m eval.run --run-id memory-hydration-policy-regression-v1 --suite policy --fixture eval/fixtures/supervisor_policy_cases.jsonl --comparison-contract eval/contracts/memory-hydration-policy-regression-v1.json
./venv/Scripts/python.exe -B -m eval.run --run-id memory-hydration-component-regression-v1 --suite intent --fixture eval/fixtures/intent_contract_cases.jsonl --comparison-contract eval/contracts/memory-hydration-component-regression-v1.json
```

五项旧 Memory Graph case 有预期变化：新增 hydrate_context、每轮 Redis 读一次、Redis-only marker 出现在 reasoning Prompt；messages 仍不含此 marker。旧 fixture 没有模拟 API 把第一轮消息写入 Redis，因此 checkpoint-only first-turn 仍不会进入业务 Prompt；新 follow-up case 和 REST/SSE 测试真实模拟持久化写入后证明历史可见。Intent/Policy/Integration 的新增节点序列单独声明 intentional change，所有 LLM call counts 保持。原 fixture、FakeLLM 和历史 contract/run 不改。

额外测试覆盖同一 checkpoint 切换 session 后不泄漏旧 messages、receipt 消费、两个 ShortTermMemory/Graph 实例共享 RecordingRedis 恢复、缺 session 不查询 default、空/模拟过期读取清空旧 context、连接不可用时原 fallback 可 hydrate、已有连接 lrange 失败在任何 LLM/工单写入前传播，以及历史“我是 owner”不能绕过 Store ownership。新实例恢复是受控 Redis 边界测试，未运行真实 Redis 持久化、TTL 时间或跨 worker 测试。

剩余限制：Redis/fallback TTL 不一致；粗略 token estimate；无 summary/active entities/context sufficiency Agent；MemorySaver 进程级且无跨 worker checkpoint，checkpoint messages 本身仍可增长。history 不是 DB/Tool 事实或授权来源，Prompt 标注不等于已解决 prompt injection 或模型幻觉。无历史时程序不注入旧实体，context_available=False 留作后续 clarification 边界，不能据此宣称模型不会猜编号。API session_id 的访问授权和 Redis 运行可靠性未在本阶段解决。
