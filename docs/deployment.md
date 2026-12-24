# 部署指南

## 1. 本地开发环境

### Python 服务（agent-service）

```bash
cd agent-service
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env 填入你的API Key
python scripts/setup_local_auth.py
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

访问: http://127.0.0.1:8000/docs (Swagger UI)

## 2. Docker部署

### 单服务启动

```bash
# 单服务构建启动
cd agent-service
docker build -t smart-cs-agent .
docker run -p 8000:8000 --env-file .env smart-cs-agent
```

### Docker Compose 一键启动

```bash
docker-compose up -d
```

## 3. API接口说明

所有三个版本提供统一的REST API：

### POST /api/chat — 聊天接口

```json
// Request
{
  "message": "我想了解一下理财产品A",
  "user_id": "user_001",
  "session_id": "optional-session-id"
}

// Response
{
  "response": "关于理财产品A...",
  "session_id": "xxx",
  "intent": "knowledge_rag",
  "compliance_passed": true
}
```

### GET /api/history/{session_id} — 对话历史

### GET /api/tools — MCP工具列表

### GET /api/metrics — 系统指标

### GET /health — 健康检查

## 4. 环境变量说明

| 变量 | 说明 | 默认值 |
|------|------|--------|
| OPENAI_API_KEY | LLM API密钥 | 无 |
| OPENAI_BASE_URL | API端点 | https://api.openai.com/v1 |
| MODEL_NAME | 模型名称 | gpt-4o |
| REDIS_URL | Redis地址 | redis://localhost:6379/0 |
| OTEL_SERVICE_NAME | 追踪服务名 | smart-cs-multi-agent |
| OTEL_EXPORTER_OTLP_ENDPOINT | OTLP端点 | http://localhost:4317 |
