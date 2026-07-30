@"
# 🧠 AI 智能助手

基于 **LangGraph + FastAPI + Vue 3 + MCP** 构建的多功能智能问答系统，集成医疗知识检索、天气查询、路线规划三大核心能力。

---

## 📋 功能概览

| 模块 | 功能 | 说明 |
|------|------|------|
| 🏥 医疗知识查询 | 疾病信息检索 | 基于 Neo4j 图数据库，支持疾病症状、病因、药物、饮食宜忌、就诊科室等查询 |
| 🌤️ 天气查询 | 实时天气 + 预报 | 支持国内任意城市实时天气和未来3天预报 |
| 🗺️ 路线规划 | 驾车路线规划 | 支持城市内/城市间驾车路线，多种策略（速度优先/不走高速/躲避拥堵） |
| 📧 邮箱验证 | 验证码登录 | 发送邮箱验证码，安全登录 |

---

## 🛠️ 技术栈

### 后端

| 技术 | 版本 | 用途 |
|------|------|------|
| Python | 3.10+ | 编程语言 |
| FastAPI | 最新 | Web 框架 |
| LangGraph | 最新 | AI Agent 框架 |
| MCP | 最新 | 工具服务协议（Agent 与工具解耦） |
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

---

## 📁 项目结构

```
health-ai-assistant/
├── rag_app/                          # 前端 (Vue 2)
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── assets/
│   │   ├── router/
│   │   │   └── index.js
│   │   ├── views/
│   │   │   ├── Login.vue
│   │   │   ├── Register.vue
│   │   │   └── Chat.vue
│   │   ├── App.vue
│   │   └── main.js
│   ├── package.json
│   └── vue.config.js
│
├── rag_server/                        # 后端 (FastAPI)
│   ├── ai/                            # AI 智能体
│   │   ├── LoadAgent.py
│   │   ├── LoadLLM.py
│   │   └── LoadTools.py
│   ├── chat/                          # 对话模块
│   │   ├── controller/
│   │   ├── dao/
│   │   ├── entity/
│   │   ├── service/
│   │   └── utils/
│   ├── users/                         # 用户模块
│   │   ├── controller/
│   │   ├── dao/
│   │   └── service/
│   ├── mymcp/                         # 🔥 MCP 核心模块
│   │   ├── MCPClient.py
│   │   └── MCPServer.py
│   ├── utils/                         # 公共工具
│   │   ├── RouteUtil.py
│   │   └── WeatherUtil.py
│   ├── common/
│   │   └── ResponseUtil.py
│   └── main.py
│
├── .env                               # 环境变量
├── .gitignore
└── README.md
```

---

## 🚀 快速开始

### 环境要求

| 组件 | 版本 |
|------|------|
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
# 通义千问 API
DASHSCOPE_API_KEY=你的通义千问API密钥

# 高德地图 API
AMAP_KEY=你的高德地图API密钥

# MySQL 数据库
DB_PASSWORD=你的MySQL密码

# 邮箱配置
MAIL_USERNAME=发件邮箱@qq.com
MAIL_PASSWORD=邮箱授权码

# Neo4j 图数据库
NEO4J_PASSWORD=你的Neo4j密码
```

### 3. 安装依赖

```bash
# 后端
cd rag_server
pip install -r requirements.txt

# 前端
cd rag_app
npm install
```

### 4. 启动服务

```bash
# 终端1: 启动 MCP 服务器
cd rag_server/mymcp
python MCPServer.py

# 终端2: 启动后端
cd rag_server
python main.py

# 终端3: 启动前端
cd rag_app
npm run serve
```

### 5. 访问应用

打开浏览器：`http://localhost:8080`

---

## 📡 API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/users/sendEmail` | 发送验证码 |
| POST | `/users/verifyCode` | 验证验证码 |
| POST | `/users/register` | 用户注册 |
| GET | `/chat/chatNoAgentStream` | 流式对话 |
| GET | `/history/queryHistoryByEmail` | 查询历史列表 |
| POST | `/history/saveChatResult` | 保存对话 |
| DELETE | `/history/deleteHistory` | 删除历史 |

---



## 👨‍💻 作者

[@gxt102](https://github.com/gxt102)
"@ | Out-File -FilePath README.md -Encoding utf8
```

