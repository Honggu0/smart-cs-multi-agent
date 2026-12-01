# 本地演示启动与认证

当前已接通真实 Agent/Graph、语义检索、工单本地工具链和基础认证。**工单仍为内存存储，尚未完成持久化与幂等写入，本地完整验收仍在推进。** 原作者文档与 License 保持不变。

## 1. 环境

在 `python-impl` 根目录运行命令。本机已有 `.venv-rag-runtime`，包含真实 CPU SentenceTransformers 及主项目依赖。本轮真实应用启动验证使用的也是这个 Python。

新机器需要先建立 Python 3.11 环境并安装原有 `requirements.txt`、可选 `requirements-embedding.txt`；测试工具在 `requirements-eval.txt`。本轮没有修改这些依赖文件。embedding 模型需预先准备，服务不会自动联网下载模型。

## 2. 演示凭据

本机已经生成：

- `.local/auth.json`：服务端 token SHA256 摘要和会话签名密钥。
- `.local/demo-credentials.json`：两个演示用户的原始 token，仅供本地读取。

这两个文件不要提交、分享或写入实验报告。`.gitignore` 已排除 `.local/`。Windows 上请使用当前账户自己的目录权限保护这些文件；脚本的 POSIX mode 参数不等同于 Windows ACL 加固。

新机器首次初始化：

```powershell
.\.venv-rag-runtime\Scripts\python.exe -B scripts/setup_local_auth.py
```

脚本拒绝覆盖已存在的 `.local` 目录。已有凭据不需要重新生成；若配置损坏，先由人工备份并处理，不要为了启动而自动轮换签名密钥。

## 3. 启动

确认现有 `.env` 中的业务 LLM 配置有效。保持密钥只在本机配置中，不要复制到聊天或报告。业务对话将调用该配置对应的 LLM 服务；本轮验证没有发送业务对话。

在项目根目录开启一个 PowerShell 终端：

```powershell
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
$env:EMBEDDING_PROVIDER = 'sentence_transformers'
$env:EMBEDDING_MODEL = 'D:\develop\model\bge-large-zh-v1.5'
$env:SMARTCS_AUTH_FILE = (Join-Path (Get-Location) '.local\auth.json')
$env:OTEL_EXPORTER_OTLP_ENDPOINT = ''
.\.venv-rag-runtime\Scripts\python.exe -B -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

本机既有 `.env` 的 `HOST` 是 `0.0.0.0`，本轮没有改动该私有配置。上面使用明确的 Uvicorn 参数，将本地演示限定在 loopback。不要用旧 `.env` 的监听地址来推断这一条命令的监听范围。

打开 `http://127.0.0.1:8000/`，从 `.local/demo-credentials.json` 在本机读取一个演示用户 token，填入页面的“本地访问凭据”并验证身份。然后发送合成的知识咨询或工单请求。不要双击 HTML 文件启动页面。

切换另一个演示用户时重新验证身份；页面会清空当前会话、消息和历史显示。token 仅存于页面 JavaScript 内存，不存入 localStorage、sessionStorage 或 cookie。刷新页面需要再次输入。

## 4. 身份与会话契约

- `/api/me`、聊天、SSE、历史、工具和指标接口需要 `Authorization: Bearer <token>`。
- `/health` 和前端静态资源无需认证。
- 新请求可以省略 `user_id`，Graph 身份由服务端认证结果决定。兼容传入的 `user_id` 必须与认证用户一致，否则 403。
- 新会话由服务端生成，后续请求使用返回的 `session_id`。签名同时绑定用户；其他用户不能读历史或复用该 checkpoint。
- 旧的未签名 session ID 不会自动认领，返回 403。没有对旧会话做隐含 ownership 迁移。
- 会话 ID 不是登录凭据：访问它仍然需要该用户有效 token。
- 原始工具调用端点即使有用户 token，也不会获得内部 Ticket 执行上下文；Ticket 业务操作通过 Agent 的受验证链路执行。

token 是长期有效的本地演示凭据，没有密码登录、账号注册、MFA 或服务端登录会话。页面“退出”只清除页面凭据，不撤销 token。撤销/替换 token 需要人工更新摘要配置并重启服务。轮换签名密钥会使旧 session ID 全部失效。此方案用于 loopback 演示，不能据此宣称公网部署安全。

## 5. 验证

```powershell
.\venv\Scripts\python.exe -B -m unittest discover -s eval/tests -q
.\venv\Scripts\python.exe -B -m ruff check --config eval/ruff.toml eval api scripts
node --check frontend/app.js
.\venv\Scripts\python.exe -B -m eval.run --verify eval/runs/api-auth-v1
```

真实应用启动证据在 `eval/runs/local-app-auth-semantic-smoke-v2`。它使用本地 BGE、临时 FAISS 路径、现有本地认证配置及真实应用 lifespan，验证身份/工具/前端 HTTP 路由；没有业务 LLM 调用。浏览器完整交互与真实业务 LLM 对话仍需单独验收。

每次重新生成实验产物必须使用新 run ID，不能覆盖旧目录。

## 6. 工单持久化与下一阶段

API 工单现已保存到项目目录下 `.local/tickets.sqlite3`，重启后可由原用户凭工单号查询。可用 `TICKET_DB_PATH` 指定另一个稳定的本地文件路径。数据库损坏、版本不支持或路径不可用时启动失败，不会偷偷降级为内存。先前内存工单无法追回。单独调用 Graph 的程序需要注入持久化 tool client；默认 fixture 仍使用内存。

备份时先停止应用，将数据库复制到受保护目录；先验证恢复副本再替换活动数据库。数据库包含用户工单内容，不能提交到版本库或放在静态资源目录。

下一阶段单独处理幂等写入与未知结果恢复；当前重复提交 create 仍可能产生多张工单。Redis 不可用时的聊天 fallback 仍为进程内存，重启会丢失且 TTL 尚不一致；MemorySaver 也仍是进程级。证据与边界见 `eval/PHASE18_TICKET_PERSISTENCE.md`。
