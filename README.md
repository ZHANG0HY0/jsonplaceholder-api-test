# JSONPlaceholder 接口自动化测试

仓库地址：https://github.com/ZHANG0HY0/jsonplaceholder-api-test

基于 **Pytest + Requests** 的接口自动化工程，被测对象为公开 REST 服务 `https://jsonplaceholder.typicode.com`。
共 **37 条用例**，覆盖增删改查、过滤分页、异常边界、响应契约、响应时间五类场景，支持 Allure 报告与 GitHub Actions 每日巡检。

当前执行结果：**37 passed，约 14–20 秒**（2026-11-28 本机实测，耗时随公网波动）。

## 技术栈

| 用途 | 选型 |
| --- | --- |
| 请求发送 | Requests（Session 复用连接） |
| 用例框架 | Pytest（fixture 分层、参数化、marker） |
| 报告 | Allure（结果数据 + 图形报告）、pytest-html（单文件 HTML，双击即看） |
| 持续集成 | GitHub Actions（push / PR / 每日定时） |

## 目录结构

```
jsonplaceholder-api-test/
├── config/
│   └── settings.py          # base_url、超时、SLA，全部走环境变量
├── api/
│   ├── client.py            # HTTP 薄封装：超时、日志、耗时统计
│   ├── posts_api.py         # Posts 资源方法
│   ├── users_api.py         # Users 资源方法
│   └── comments_api.py      # Comments 资源方法
├── data/
│   └── test_data.py         # 测试数据与字段契约定义
├── utils/
│   ├── assertions.py        # 断言封装（失败信息带响应现场）
│   └── logger.py            # 控制台 + 文件双输出日志
├── tests/
│   ├── test_posts_crud.py   # 增删改查主链路（7 条）
│   ├── test_posts_query.py  # 过滤与分页（7 条）
│   ├── test_negative.py     # 异常与边界（8 条）
│   ├── test_contract.py     # 字段契约、Content-Type、幂等（7 条）
│   ├── test_users.py        # 用户资源（3 条）
│   ├── test_comments.py     # 评论资源与一致性（3 条）
│   └── test_performance.py  # 响应时间冒烟（2 条）
├── conftest.py              # 全局 fixture、失败时自动附带响应体
├── pytest.ini               # 用例目录、marker、报告输出
├── requirements.txt
├── run.ps1                  # 一键执行并生成报告
├── .github/workflows/api-test.yml
└── report/                  # 运行产物（已 gitignore）
```

## 快速开始

```powershell
cd jsonplaceholder-api-test

python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python -m pytest
```

也可以直接执行一键脚本（自动识别 `.venv`、跑完后生成报告）：

```powershell
.\run.ps1
```

> 若 PowerShell 拦截激活脚本，执行 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` 后重试。

## 常用命令

```powershell
python -m pytest                          # 全量 37 条
python -m pytest -m smoke                 # 只跑核心冒烟
python -m pytest -m negative              # 只跑异常与边界
python -m pytest tests/test_posts_crud.py # 单文件
python -m pytest -k "pagination"          # 按名称筛选
python -m pytest --maxfail=1              # 首个失败即停，适合 CI 门禁
```

切换被测环境无需改代码：

```powershell
$env:API_BASE_URL = "http://127.0.0.1:8000"
$env:API_SLA_MS   = "1000"
python -m pytest
```

## 报告怎么看

1. **pytest-html（推荐，零依赖）**：直接双击 `report/pytest-report.html`，单文件自带样式，可看每条用例耗时、失败堆栈、环境信息。
2. **Allure（图形报告）**：`allure-pytest` 已把结果写入 `report/allure-results`，需要本机有 Allure 命令行：

```powershell
npm install -g allure-commandline       # 自带 JRE，无需单独装 Java
allure generate report/allure-results -o report/allure-report --clean
python -m http.server 8000 -d report/allure-report   # 浏览器访问 http://localhost:8000
```

Allure 报告依赖 AJAX 读取数据，必须用 http 打开，直接双击 `index.html` 会白屏。
CI 中已自动完成上述步骤，报告作为 artifact 上传。

## 用例矩阵

| 模块 | 文件 | 条数 | 覆盖点 |
| --- | --- | --- | --- |
| 增删改查 | test_posts_crud.py | 7 | 列表 100 条与结构、详情命中、创建回显 id、PUT 替换、PATCH 只改 title 不动 body、删除空响应、删除不持久化 |
| 查询过滤分页 | test_posts_query.py | 7 | userId 过滤生效、过滤不存在的用户返回空数组、`_limit` / `_page` / 越界页、分页切片连续无跳号、过滤与分页组合 |
| 异常与边界 | test_negative.py | 8 | 越界 id、非数字 id、负数 id、未定义路由、空对象创建、字段类型错误、2000 字符超长字段、中文与 emoji 编码无损、缺必填字段 |
| 契约与幂等 | test_contract.py | 7 | 字段集合精确匹配、users 嵌套对象、comments 结构、3 个端点 Content-Type、两次 GET 结果一致 |
| 用户资源 | test_users.py | 3 | 列表 10 条、详情、不存在用户 404 |
| 评论资源 | test_comments.py | 3 | 嵌套路由归属、嵌套路由与 `postId` 过滤结果一致、详情 |
| 性能冒烟 | test_performance.py | 2 | 列表与详情单次耗时 ≤ 3000 ms |

## 设计说明

- **分四层，用例层不碰 HTTP 细节**：`config` 管环境 → `api` 按资源封装方法名 → `conftest` 提供资源级 fixture → `tests` 只写业务断言。新增接口只需在 `api/` 加一个类，用例不必关心 URL 怎么拼。
- **Session 级复用连接**：37 条用例共用 1 个 `requests.Session`，避免反复建连，全量执行 14 秒。
- **断言集中封装**：状态码、JSON 合法性、字段存在性、字段类型、回显一致性、Content-Type、耗时各有独立函数，失败信息统一带 `url` 与响应体片段，排查不用再手工打印。
- **数据与脚本分离**：请求体、契约字段、分页参数集中在 `data/test_data.py`，改数据不动用例逻辑。
- **失败自动留证**：`pytest_runtest_makereport` 钩子在用例失败时把最后一次请求的方法、URL、状态码、耗时和响应体挂进 Allure 报告。
- **参数化替代复制粘贴**：非法 id、分页组合、Content-Type 校验都用 `parametrize`，新增一组数据只加一行。

## 实测发现的接口问题（重要）

公共 mock 服务"只回显、不校验"，以下行为已被用例固化，回归时一旦变化会立刻暴露：

| 现象 | 实测证据 | 真实业务应有的处理 |
| --- | --- | --- |
| 创建时无必填校验 | `POST /posts` 传 `{}` → `201`，响应仅 `{"id": 101}` | 返回 `400`，提示缺失 title / body / userId |
| 创建时无类型校验 | `title` 传数字 `12345` → `201`，回显仍是数字 | 返回 `400/422`，或强制转换为字符串 |
| 删除不持久化 | `DELETE /posts/2` → 200，随后 `GET /posts/2` 仍 200 且数据完整 | 删除后应 `404/410` |
| PUT 语义不完整 | `PUT /posts/1` 只回显提交字段 + id，未返回完整对象 | 返回替换后的完整资源 |

这些用例写在 `tests/test_negative.py` 与 `test_posts_crud.py` 中，断言的是**服务端实际行为**并标注缺陷属性，而不是把缺陷当成正确结果——目的是留下可回归的证据。
同时该服务无鉴权、无速率限制，**不适合**用来做权限与安全类结论。

## 持续集成

`.github/workflows/api-test.yml` 已配置：push / PR 到 main 自动执行，每天 09:00（北京时间）定时巡检一次，用于发现公共接口行为漂移。流程为安装依赖 → 执行用例 → 装 Allure 命令行 → 生成报告 → 上传 `report/` 作为 artifact（保留 14 天）。

## 写进简历的口径

可按实际产物更新为：

> 基于 Pytest + Requests 搭建接口自动化工程，以 JSONPlaceholder 为被测对象，设计 37 条用例覆盖 CRUD、过滤分页、异常边界、响应契约与响应时间五类场景；采用 config / api / fixture / tests 四层结构，Session 复用连接，Allure + pytest-html 双报告，GitHub Actions 每日定时巡检；全量执行约 15 秒，通过率 100%，并记录 4 项接口校验缺失问题。

## 可继续扩展

- 接入真实业务系统：只改 `API_BASE_URL`，在 `api/` 增加资源类，用例结构不变。
- 增加鉴权：在 `ApiClient` 注入 token fixture（登录接口取 token 后写入 `session.headers`）。
- 数据驱动升级：`data/` 下改为 YAML / Excel，配合 `pytest_generate_tests` 动态生成用例。
- 数据库校验：创建/删除类用例补一条 SQL 断言，做"接口 + 库"双层校验。
- 压力与并发：单接口基准用 `locust` 或 `pytest-xdist` 并行执行。
- 质量门禁：CI 增加 `--maxfail=1`、失败自动提 issue、报告发布到 Pages。
