# API Test Framework

一个基于 `LangChain + Pytest + Pydantic + Swagger(OpenAPI)` 的接口测试框架，适合做以下事情：

- 从 Swagger/OpenAPI 文档自动生成基础契约测试
- 用 Pydantic 管理环境配置、测试用例模型、断言模型
- 用 LangChain 基于接口描述补充测试设计思路
- 用 Pytest 组织执行、参数化和报告输出

## 目录结构

```text
api-test-framework/
├─ framework/
│  ├─ assertions/
│  ├─ client/
│  ├─ config/
│  ├─ langchain_ext/
│  ├─ models/
│  └─ swagger/
├─ examples/
│  └─ swagger/
├─ tests/
└─ conftest.py
```

## 快速开始

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .
pytest
```

## 环境变量

复制 `.env.example` 为 `.env`，按需修改：

```env
BASE_URL=https://petstore3.swagger.io/api/v3
OPENAPI_SOURCE=examples/swagger/petstore_openapi.json
REQUEST_TIMEOUT=20
ENABLE_LLM_CASE_DESIGN=false
LLM_MODEL_NAME=gpt-4o-mini
LLM_BASE_URL=
OPENAI_API_KEY=
```

## 运行方式

```bash
pytest -m contract
pytest --base-url=https://petstore3.swagger.io/api/v3
pytest --openapi-source=examples/swagger/petstore_openapi.json
pytest --html=reports/report.html
pytest -m contract --alluredir=reports/allure-results
```

启用 LangChain AI 测试设计：

```bash
set ENABLE_LLM_CASE_DESIGN=true
set OPENAI_API_KEY=your_key
pytest -m contract
```

## Allure 报告

1. 生成结果文件：

```bash
pytest -m contract --alluredir=reports/allure-results
```

2. 本地打开报告（需已安装 Allure CLI）：

```bash
allure serve reports/allure-results
```

3. 生成静态报告：

```bash
allure generate reports/allure-results -o reports/allure-report --clean
```

当前已自动接入以下 Allure 内容：
- 每条 OpenAPI 用例标题与标签（feature/story）
- 用例完整 payload 附件
- 请求参数附件
- 响应体附件（含状态码）
- 用例执行耗时附件
- 失败堆栈自动附件（failure traceback）
- `environment.properties` 自动生成（记录 base url、openapi 源、超时、LLM 开关等）
- `categories.json` 自动生成（断言失败、超时、连接失败、5xx、数据/模式问题自动分类）

## 框架设计

1. `framework/swagger/parser.py`
   负责读取本地 Swagger/OpenAPI JSON/YAML 文件。
2. `framework/swagger/builder.py`
   负责把 OpenAPI 路径定义转成可执行的测试用例。
3. `framework/langchain_ext/test_designer.py`
   负责通过 LangChain 对接口测试点进行 AI 补全。
4. `framework/client/http_client.py`
   负责统一发送 HTTP 请求。
5. `framework/assertions/response_assert.py`
   负责响应状态码、字段、关键字断言。

## 推荐扩展

- 接入鉴权 Token 自动刷新
- 引入 Allure 或企业内部报告平台
- 增加数据库断言、消息队列断言
- 加入 CI/CD 流水线执行
