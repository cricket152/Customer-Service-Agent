# Customer-Service-Agent

学习视频：https://www.bilibili.com/video/BV1yjz5BLEoY，代码写了一半，前端构建以及bug修复由GPT5.5完成

这是一个面向扫地机器人/扫拖一体机器人购物信息检索与售后咨询场景的智能客服 Agent。项目集成了 RAG 知识库检索、LangChain 工具调用、个性化使用报告生成和 Streamlit 本地对话前端，可用于回答选购建议、使用保养、故障排查、环境适配等问题。

## 技术栈

- Python 3.10
- LangChain / LangGraph：Agent 编排、工具调用与中间件
- Chroma：本地向量数据库
- DashScope Embeddings：文本向量化
- DeepSeek Chat API：对话模型
- Streamlit：本地 Web 对话前端
- PyYAML / python-dotenv：配置与环境变量管理
- PyPDFLoader / TextLoader：PDF 和文本知识文件加载

## 功能特性

- RAG 知识库检索：从 `data/` 中的扫地机器人知识资料检索相关内容，再交给大模型总结。
- 多工具调用：支持天气、用户位置、用户 ID、当前月份、外部使用记录查询等工具。
- 个性化报告生成：基于 `data/external/records.csv` 查询用户月度使用记录，并生成 Markdown 风格报告。
- 动态提示词切换：普通问答使用主提示词，报告生成场景自动切换报告提示词。
- Streamlit 对话前端：支持聊天记录展示、连续对话、清空对话和错误提示。
- 配置化管理：模型、向量库、提示词路径等均放在 `config/` 目录。

## 项目结构

```text
Customer-Service-Agent
├── streamlit_app.py            # Streamlit 本地对话前端
├── agent
│   ├── main.py                 # Agent 组装与 CLI 入口
│   ├── middleware.py           # 工具监控、模型调用日志、动态提示词切换
│   └── tools
│       └── agent_tools.py      # Agent 工具集合
├── config
│   ├── agent_config.yml        # 模型和外部数据配置
│   ├── chroma_config.yml       # Chroma 与文本切片配置
│   ├── prompts_config.yml      # 提示词文件路径
│   └── rag_config.yml          # RAG 预留配置
├── data
│   ├── external/records.csv    # 用户使用记录
│   └── *.txt / *.pdf           # 知识库原始资料
├── model
│   └── factory.py              # ChatModel 和 Embedding 工厂
├── prompts
│   ├── main_prompts.txt        # 主 Agent 提示词
│   ├── rag_prompts.txt         # RAG 总结提示词
│   └── report_prompts.txt      # 报告生成提示词
├── rag
│   ├── vector_stores.py        # 文档加载、切片、入库与检索器
│   └── rag_summarize.py        # RAG 检索总结链
└── utils
    ├── file_loader.py          # 文件加载与 MD5 工具
    ├── get_path.py             # 路径工具
    ├── logger_handler.py       # 日志工具
    ├── prompts_loader.py       # 提示词加载
    └── yaml_loader.py          # YAML 配置加载
```

## 环境准备

推荐使用 Conda 环境：

```powershell
conda activate langchainAIpy
```

如果本机 `conda activate` 不方便，也可以直接使用环境中的 Python：

```powershell
S:\Conda\envs\langchainAIpy\python.exe
```

安装依赖示例：

```powershell
pip install langchain langchain-core langchain-community langchain-openai langchain-chroma langgraph streamlit python-dotenv pyyaml pypdf dashscope
```

## 环境变量

复制 `.env.example` 为 `.env`，并填入自己的模型服务配置：

```powershell
copy .env.example .env
```

`.env` 示例：

```text
DEEPSEEK_API_KEY=your_deepseek_api_key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DASHSCOPE_API_KEY=your_dashscope_api_key
```

注意：`.env` 包含敏感信息，不应提交到 GitHub。

## 使用方法

### 1. 构建或更新向量库

首次运行或更新 `data/` 下知识文件后，执行：

```powershell
python -m rag.vector_stores
```

该命令会读取 `data/` 中的 `.txt` / `.pdf` 文件，切片后写入 Chroma 向量库。

### 2. 启动命令行 Agent

```powershell
python -m agent.main
```

输入问题后即可对话，输入 `exit` 或 `quit` 退出。

### 3. 启动 Streamlit 前端

```powershell
python -m streamlit run streamlit_app.py --server.address 127.0.0.1 --server.port 8501
```

浏览器访问：

```text
http://127.0.0.1:8501
```

### 4. 示例问题

```text
小户型适合哪类扫地机器人？
扫地机器人主刷缠绕严重怎么办？
南方潮湿天气适合用扫拖一体机器人吗？
帮我生成本月使用报告
```

## 配置说明

`config/agent_config.yml`：

```yaml
model_name: deepseek-v4-pro
embedding_name: text-embedding-v4
external_data_path: data/external/records.csv
```

`config/chroma_config.yml`：

```yaml
collection_name: Chroma
persist_directory: chroma
chunk_size: 200
overlap: 20
k: 3
md5_path: md5.txt
allow_file_list: ["txt", "pdf"]
data_path: data
```

## 验证命令

```powershell
python -m compileall streamlit_app.py agent model rag utils
python -c "from agent.main import build_agent; app=build_agent(); print(type(app).__name__)"
```

## 注意事项

- 项目依赖外部模型 API，运行问答前需要配置有效的 `DEEPSEEK_API_KEY`。
- RAG 检索需要 DashScope Embedding 能正常访问，通常还需要配置 `DASHSCOPE_API_KEY`。
- 日志文件、`.env`、IDE 配置和运行过程生成的临时文件不建议提交。
- 当前天气、用户位置和用户 ID 工具仍为模拟实现，可按业务需要替换为真实接口。
