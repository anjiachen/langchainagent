# 自主规划 Agent（LangChain + LangGraph + Moonshot + 自定义工具）

本项目提供一个可直接运行的 Agent：
- 大脑：Moonshot Kimi（`kimi-k2-0905-preview`）
- 规划与执行：LangGraph ReAct Agent
- 工具：
  - `bocha_search`：Bocha 搜索（联网检索）
  - `domain_qa`：问答接口（结构化回答）

## 1. 环境准备

建议使用 Python 3.10+。在项目根目录执行：

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

如不方便使用虚拟环境，也可直接：

```bash
pip install -r requirements.txt
```

## 2. 运行（CLI）

- 普通模式：
```bash
python -m src.main 你想问的问题
```
- 交互输入：
```bash
python -m src.main
```
- 查看“思考/规划/执行”全过程（--trace）：
```bash
python -m src.main --trace 你想问的问题
```

## 3. 前端页面（Streamlit）

启动页面：
```bash
streamlit run src/frontend/app.py
```
打开浏览器访问终端输出的本地地址，输入问题后点击“开始执行”，即可实时看到：
- 思考/规划（LLM自然语言思考）
- 计划调用的工具与参数
- 工具返回结果（已做长度截断）
- 最终回答

## 4. 配置

- 默认已内置密钥的回退值，可直接运行。
- 也可以在根目录创建 `.env`，或修改 `.env.example` 并重命名为 `.env`：

```env
MOONSHOT_API_KEY=你的MoonshotKey
BOCHA_API_KEY=你的BochaKey
QA_API_KEY=你的问答Key
```

## 5. 工作方式

- Agent 会先思考，再按需调用工具：
  - 需要最新资讯/网页检索 → `bocha_search`
  - 需要直接问答/总结 → `domain_qa`
- 最终将工具结果进行提炼，输出中文答案。

## 6. 常见问题

- 如果看到 `urllib3 NotOpenSSLWarning`，是 macOS 系统 Python 与 LibreSSL 版本提示，不影响运行；如需可升级 pip/换 Python 版本。
- 网络需可访问：
  - `https://api.moonshot.cn/v1`
  - `https://api.bochaai.com/v1/ai-search`
  - `https://swl.qutke.com/api/v1/chat/completions`
- 调整模型或超参，编辑 `src/config.py` 与 `src/agent/agent.py`。

## 7. 云端部署

### 7.1 Render（推荐，免服务器）

1) 将本项目上传到你的 Git 仓库（GitHub/GitLab）。
2) 打开 Render（`https://render.com`） → New + → Web Service。
3) 连接仓库后，Render 会识别到 `render.yaml`/`Procfile`，或手动填写：
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `streamlit run app.py --server.address 0.0.0.0 --server.port $PORT`
4) 在 Render 的 Environment 里添加环境变量：`MOONSHOT_API_KEY`、`BOCHA_API_KEY`、`QA_API_KEY`（如需更安全，勿把密钥写在 `render.yaml`，改为在控制台填入）。
5) 部署完成后获得公网 URL。

### 7.2 HuggingFace Spaces（可选）

1) 在 HuggingFace 创建 Space，选择 SDK: `Streamlit`。
2) 将本仓库推送到 Space（或在 Space 在线编辑器粘贴）。
3) 在 Space 的 `Settings` → `Variables and secrets` 配置密钥（`MOONSHOT_API_KEY`、`BOCHA_API_KEY`、`QA_API_KEY`）。
4) 构建完成后即可访问 Space URL。

注：上述平台免费套餐资源有限，首次构建较慢；建议将密钥放平台控制台的环境变量而非仓库文件。
