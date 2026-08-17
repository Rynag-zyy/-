# AI 智能旅游规划系统（Travel Planner Agent）

基于 **LangGraph 多智能体协作** + **Harness 安全层** + **MCP/高德地图工具** + **SSE 流式输出** 的智能旅游规划系统。

用户输入目的地、天数、预算与偏好后，系统自动完成景点 / 美食 / 酒店调研、天气查询、每日行程编排、预算分配与行程审核，并通过 SSE 实时推送 Agent 执行进度，配合高德地图按天分色可视化展示。

## 核心卖点

1. **多智能体协作**：LangGraph `StateGraph` + `Conditional Edge` 实现 Supervisor → Searcher → Weather → Planner → Reviewer 路由，Reviewer 发现问题自动回退 Planner 重写（最多 2 次）。
2. **Harness 安全层**：输入越狱检测、手机号 / 身份证脱敏、工具权限白名单校验、节点耗时 / Token / 工具调用全链路日志、全局异常兜底。
3. **SSE 流式响应**：`data: {"step": "正在搜索成都景点...", "progress": 20}` 逐步推送进度，最终带完整结果。
4. **MCP 工具集成**：优先走 `amap-mcp-server`，未配置时自动降级为高德 REST API；工具 Schema 通过 `inspect` 反射自动提取。

## 架构

```mermaid
graph TD
    User[用户输入] --> Harness[Harness 安全层]
    Harness --> Supervisor[Supervisor 主管节点]
    Supervisor --> Searcher[Searcher 搜索景点/餐厅/酒店]
    Supervisor --> Weather[Weather 查询天气]
    Searcher --> MCP[MCP/高德 API]
    Weather --> MCP
    Searcher --> Planner[Planner 规划行程]
    Weather --> Planner
    Planner --> Reviewer[Reviewer 审核行程]
    Reviewer -- 有问题且<3次 --> Planner
    Reviewer -- 通过 --> Output[SSE 流式输出]
    Output --> Frontend[Vue 3 前端]
```

## 技术栈

| 层 | 技术 |
| --- | --- |
| 后端 | Python 3.12 / FastAPI / LangGraph / DeepSeek API / httpx / MCP / SQLite |
| 前端 | Vue 3 / TypeScript / Vite / Tailwind CSS / 高德地图 JS API 2.0 / SSE |
| 安全 | Harness 安全层（越狱检测 + 脱敏 + 权限白名单 + 全链路日志 + 异常兜底） |
| 部署 | Docker + Docker Compose（可选） |

## 目录结构

```
D:\旅游
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI 入口 / 日志 / 健康检查
│   │   ├── config.py          # 环境变量配置（pydantic-settings）
│   │   ├── models.py          # Pydantic 数据模型
│   │   ├── llm.py             # DeepSeek OpenAI 兼容客户端
│   │   ├── deps.py            # 全局单例（lru_cache）
│   │   ├── session_pool.py    # defaultdict 用户级 Agent 池 + TTL 回收
│   │   ├── harness/           # Harness 安全层
│   │   ├── agents/            # LangGraph 节点 + StateGraph
│   │   ├── tools/             # 高德工具 / MCP Client / 本地知识库
│   │   ├── storage/           # SQLite 历史 + 向量检索（ChromaDB/内存）
│   │   └── routers/trip.py    # /trip/plan(SSE) /trip/stream /trip/history
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/
    │   ├── api/client.ts      # axios + SSE(fetch ReadableStream)
    │   ├── components/        # PlanForm / ProgressSteps / ItineraryCard / MapView
    │   └── views/Home.vue     # 主页面：表单 + 进度 + 地图 + 结果 + 导出
    ├── vite.config.ts
    └── package.json
```

## 快速开始

### 1. 后端

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # 填入 LLM_API_KEY / GAODE_API_KEY
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 2. 前端

```bash
cd frontend
npm install
npm run dev             # http://localhost:5173
```

vite 已配置 `/api` 与 `/health` 代理到 `http://127.0.0.1:8000`。

### 3. 验证

```bash
curl http://localhost:8000/health
# {"status":"ok","version":"1.0.0","services":{"llm":"deepseek","amap":"rest","vector_store":"memory","langgraph":"ok"}}
```

### 4. SSE 流式测试

```bash
curl -N -X POST "http://localhost:8000/api/trip/plan?stream=true" \
  -H "Content-Type: application/json" \
  -d '{"destination":"成都","days":3,"budget":3000,"preferences":["历史文化","美食"],"session_id":"user_001"}'

# data: {"step":"收到规划请求，启动多智能体...","progress":5}
# data: {"step":"正在搜索成都景点...","progress":20}
# data: {"step":"找到 20 个热门景点","progress":40}
# data: {"step":"查询成都天气...","progress":60}
# data: {"step":"生成每日行程计划...","progress":80}
# data: {"step":"行程规划完成！","progress":100,"result":{...}}
```

## 环境变量

见 `backend/.env.example`：

| 变量 | 说明 |
| --- | --- |
| `LLM_API_KEY` | DeepSeek API Key（可切换任意 OpenAI 兼容厂商） |
| `LLM_BASE_URL` | 模型地址，默认 `https://api.deepseek.com` |
| `LLM_MODEL` | 默认 `deepseek-chat` |
| `GAODE_API_KEY` | 高德 Web 服务 Key |
| `AMAP_MCP_SERVER` | `amap-mcp-server` 启动命令，留空走 REST 兜底 |
| `DATABASE_URL` | SQLite 路径 |
| `VECTOR_STORE_DIR` | ChromaDB 持久化目录 |

## API

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/trip/plan` | 生成行程，`?stream=true` 返回 SSE 流 |
| GET | `/api/trip/stream?session_id=` | 实时推送执行进度（SSE） |
| GET | `/api/trip/history?session_id=` | 历史行程 |
| GET | `/health` | 健康检查（K8s 探针） |

## Docker 部署（可选）

```bash
docker compose up --build
# 后端 http://localhost:8000 · 前端 http://localhost:5173
```

## 非功能特性

- **可观测性**：每个节点执行耗时、Token 消耗、工具调用链均写入 `backend/logs/app.log`
- **可扩展性**：工具在 `tools/amap_tools.py` 注册、模型在 `.env` 切换、意图路由在 `agents/reviewer.py` 调整
- **安全性**：API Key 仅从环境变量读取，Harness 拦截越狱输入与高风险工具，敏感数据自动脱敏