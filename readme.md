# 🧠 AI 智能助手

基于 **LangGraph + FastAPI + Vue 3 + MCP** 构建的多功能智能问答系统，集成医疗知识检索、天气查询、路线规划三大核心能力。


## 📋 功能概览
| 模块 | 功能 | 说明 |
| 🏥 **医疗知识查询** | 疾病信息检索 | 基于 Neo4j 图数据库，支持疾病症状、病因、药物、饮食宜忌、就诊科室等查询 |
| 🌤️ **天气查询** | 实时天气 + 预报 | 支持国内任意城市实时天气和未来3天预报 |
| 🗺️ **路线规划** | 驾车路线规划 | 支持城市内/城市间驾车路线，多种策略（速度优先/不走高速/躲避拥堵） |
| 📧 **邮箱验证** | 验证码登录 | 发送邮箱验证码，安全登录 |


## 🛠️ 技术栈

### 后端
| 技术 | 版本 | 用途 |
| Python | 3.10+ | 编程语言 |
| FastAPI | 最新 | Web 框架 |
| LangGraph (LangChain) | 最新 | AI Agent 框架 |
| MCP (Model Context Protocol) | 最新 | 工具服务协议（Agent 与工具解耦） |
| Neo4j | 5.x | 图数据库（医疗知识图谱） |
| MySQL | 8.0+ | 用户数据存储 |
| Redis | 6.0+ | 验证码缓存 |
| 通义千问 | Qwen3.7-Max | 大语言模型 |
| 高德地图 API | - | 天气查询 + 路线规划 |

### 前端
| 技术 | 版本 | 用途 |
|------|------|------|
| Vue | 2.x | 前端框架 |
| Vue Router | 3.x | 路由管理 |
| Element UI | - | UI 组件库 |
| Axios | - | HTTP 请求 |
| Marked + DOMPurify | - | Markdown 渲染 |


## 🏗️ 系统架构

### MCP 架构设计

本项目采用 **MCP (Model Context Protocol)** 架构，实现了 Agent 与工具服务的解耦：

```mermaid
flowchart TB
    subgraph 前端
        A[Vue 3 前端]
    end

    subgraph 后端
        B[FastAPI 服务]
        C[LangGraph Agent]
    end

    subgraph MCP
        D[MCP Server]
        E[find_email]
        F[send_email]
        G[verify_code]
        H[find_data]
        I[query_weather]
        J[query_forecast]
        K[route_planning]
    end

    subgraph 数据层
        L[(MySQL)]
        M[(Redis)]
        N[(Neo4j)]
        O[高德地图 API]
        P[QQ邮箱 SMTP]
    end

    A --> B
    B --> C
    C --> D
    D --> E & F & G & H & I & J & K
    E --> L
    F --> P
    G --> M
    H --> N
    I --> O
    J --> O
    K --> O
```

### MCP 核心优势

| 特性 | 说明 |
|------|------|
| **工具解耦** | Agent 通过 MCP 协议调用工具，工具独立部署和维护 |
| **标准化通信** | 遵循 MCP 规范，工具调用方式统一 |
| **横向扩展** | 工具可独立扩展，不影响 Agent 核心逻辑 |
| **灵活切换** | 可随时替换工具实现，无需修改 Agent 代码 |

### Agent 工作流程

```mermaid
flowchart LR
    U[用户输入] --> A[LangGraph Agent]
    A --> I{意图识别}
    I -->|医疗查询| T1[find_data]
    I -->|天气查询| T2[query_weather/forecast]
    I -->|路线规划| T3[route_planning]
    I -->|验证码| T4[send_email/verify_code]
    T1 --> N[(Neo4j)]
    T2 --> O[高德天气 API]
    T3 --> O[高德路线 API]
    T4 --> M[(MySQL)]
    T4 --> R[(Redis)]
    T1 & T2 & T3 & T4 --> R1[返回结果]
    R1 --> A
    A --> F[流式输出给用户]
```

---

## 📁 项目结构

```
health-ai-assistant/
├── rag_app/                      # 前端 (Vue 2)
│   ├── public/                   # 静态资源
│   ├── src/
│   │   ├── assets/               # 图片等资源
│   │   ├── router/               # 路由配置
│   │   ├── views/                # 页面
│   │   │   ├── Login.vue         # 登录页
│   │   │   ├── Register.vue      # 注册页
│   │   │   └── Chat.vue          # 聊天主页面
│   │   ├── App.vue               # 根组件
│   │   └── main.js               # 入口文件
│   ├── package.json
│   └── vue.config.js
│
├── rag_server/                    # 后端 (FastAPI)
│   ├── ai/                        # AI 智能体模块
│   │   ├── LoadAgent.py           # Agent 加载（LangGraph）
│   │   ├── LoadLLM.py             # LLM 加载
│   │   └── LoadTools.py           # 工具定义（MCP 客户端调用）
│   ├── chat/                      # 对话模块
│   │   ├── controller/            # 控制器
│   │   ├── dao/                   # 数据访问层
│   │   ├── entity/                # 实体类
│   │   ├── service/               # 业务逻辑
│   │   └── utils/                 # 工具类
│   ├── users/                     # 用户模块
│   │   ├── controller/
│   │   ├── dao/
│   │   └── service/
│   ├── mymcp/                     # MCP 核心模块
│   │   ├── MCPClient.py           # MCP 客户端（调用工具）
│   │   └── MCPServer.py           # MCP 服务器（注册工具）
│   ├── utils/                     # 公共工具
│   │   ├── RouteUtil.py           # 路线规划
│   │   └── WeatherUtil.py         # 天气查询
│   ├── common/                    # 公共模块
│   │   └── ResponseUtil.py        # 响应格式化
│   └── main.py                    # FastAPI 入口
│
├── .env                           # 环境变量
├── .gitignore                     # Git 忽略文件
└── README.md                      # 项目说明
```

---

## 🚀 快速开始

### 环境要求

| 组件 | 版本要求 |
|------|----------|
| Python | 3.10+ |
| Node.js | 16+ |
| MySQL | 8.0+ |
| Redis | 6.0+ |
| Neo4j | 5.x |

---

### 1. 克隆项目

```bash
git clone https://github.com/gxt102/health-ai-assistant.git
cd health-ai-assistant
```

### 2. 配置环境变量

在 `rag_server/` 目录下创建 `.env` 文件：

```env
# ===== 通义千问 API =====
DASHSCOPE_API_KEY=你的通义千问API密钥

# ===== 高德地图 API =====
AMAP_KEY=你的高德地图API密钥

# ===== MySQL 数据库 =====
DB_PASSWORD=你的MySQL密码

# ===== 邮箱配置 =====
MAIL_USERNAME=发件邮箱@qq.com
MAIL_PASSWORD=邮箱授权码

# ===== Neo4j 图数据库 =====
NEO4J_PASSWORD=你的Neo4j密码
```

#### 如何获取 API 密钥？
| 密钥 | 获取方式 |
| 通义千问 API Key | 登录阿里云 DashScope 控制台 |
| 高德地图 API Key | 登录高德开放平台 → 应用管理 |
| 邮箱授权码 | QQ邮箱 → 设置 → 账户 → POP3/IMAP/SMTP 服务 |
| Neo4j 密码 | Neo4j 数据库初始密码（默认 `neo4j`） |

---

### 3. 安装依赖

#### 后端依赖

```bash
cd rag_server
pip install fastapi uvicorn langchain langchain-openai langgraph pymysql redis neo4j python-dotenv fastmcp requests
```

#### 前端依赖

```bash
cd rag_app
npm install
```


### 4. 启动服务

#### 启动顺序

```bash
# 1. 先启动 MCP 服务器
cd rag_server/mymcp
python MCPServer.py
# 运行在 http://localhost:9000/mcp

# 2. 再启动后端 FastAPI（新终端）
cd rag_server
python main.py
# 运行在 http://localhost:8000

# 3. 最后启动前端（新终端）
cd rag_app
npm run serve
# 运行在 http://localhost:8080
```


### 5. 访问应用
打开浏览器访问：`http://localhost:8080`

## 🔧 Agent 工作原理
本项目基于 **LangGraph** 的 `create_react_agent` 构建，Agent 通过 MCP 协议调用工具：

| 步骤 | 说明 |
| ① 用户输入 | 用户在前端输入问题 |
| ② 意图识别 | Agent 识别用户意图（医疗/天气/路线/验证码） |
| ③ 工具调用 | 通过 MCP Client 调用对应工具 |
| ④ MCP Server | 执行具体业务逻辑（查数据库/调API） |
| ⑤ 结果返回 | 返回结果给 Agent |
| ⑥ 流式输出 | Agent 处理结果，流式返回给用户 |



## 🗄️ 数据库结构

### MySQL 用户表 (`users`)
| 字段 | 类型 | 说明 |
| user_id | INT | 主键，自增 |
| username | VARCHAR(50) | 用户名，唯一 |
| email | VARCHAR(100) | 邮箱，唯一 |

### Redis 缓存
| Key | 说明 | TTL |
| `{email}` | 邮箱验证码 | 60秒 |

### Neo4j 医疗知识图谱
**节点类型：**
| 节点标签 | 含义 |
| Disease | 疾病 |
| Symptom | 症状 |
| Drug | 药物 |
| Food | 食物 |
| Check | 检查项目 |
| Department | 科室 |
| Cureway | 治疗方式 |
| Dishes | 菜肴 |
| Category | 疾病分类 |

**关系类型：**
| 关系 | 说明 |
| DISEASE_SYMPTOM | 疾病 → 症状 |
| DISEASE_DRUG | 疾病 → 药物 |
| DISEASE_DO_EAT | 疾病 → 推荐食物 |
| DISEASE_NOT_EAT | 疾病 → 禁忌食物 |
| DISEASE_DEPARTMENT | 疾病 → 科室 |
| DISEASE_CHECK | 疾病 → 检查项目 |
| DISEASE_DISHES | 疾病 → 推荐菜肴 |
| DISEASE_CATEGORY | 疾病 → 分类 |
| DISEASE_ACOMPANY | 疾病 → 并发症 |
| DISEASE_CUREWAY | 疾病 → 治疗方式 |


## 📡 API 接口

### 用户模块
| 方法 | 路径 | 说明 |
| POST | `/users/sendEmail` | 发送验证码 |
| POST | `/users/verifyCode` | 验证验证码 |
| POST | `/users/register` | 用户注册 |
| POST | `/users/logout` | 退出登录 |

### 对话模块
| 方法 | 路径 | 说明 |
| GET | `/chat/chatNoAgentStream` | 流式对话 (SSE) |

### 历史记录模块
| 方法 | 路径 | 说明 |
| GET | `/history/queryHistoryByEmail` | 查询历史列表 |
| GET | `/history/queryHistoryAllById` | 查询完整对话 |
| POST | `/history/saveChatResult` | 保存对话 |
| DELETE | `/history/deleteHistory` | 删除历史 |


## 🖥️ 前端页面
| 页面 | 路径 | 说明 |
| 登录 | `/` | 邮箱验证码登录 |
| 注册 | `/register` | 新用户注册 |
| 聊天 | `/chat` | 主对话页面，支持历史记录 |


## 👨‍💻 作者
GitHub: [@gxt102](https://github.com/gxt102)

