# 校园课程智能助手

本项目基于 FastAPI 和 Vue 3，提供校园课程智能助手。Agent 支持查询课表、检索课程资料和保存学习计划三种工具：课表和计划按当前用户隔离，课程资料供已登录用户共享。

## 已包含能力

| 端 | 能力 |
| --- | --- |
| 前端 | 登录、注册、菜单主页、用户管理（管理员）、个人信息、修改密码 |
| 后端 | 登录注册、JWT、统一返回、全局异常、用户 CRUD、文件上传、静态资源挂载 |
| 数据库 | MySQL（推荐导入 `sql/backend.sql`，含表结构与演示账号） |

技术栈：Vue 3 + Element Plus + Axios · FastAPI + SQLAlchemy + JWT · MySQL。

## 环境要求

- Node.js：见 `frontend/package.json` 的 `engines`（建议 Node 22 LTS 或更高）
- Python 3.12+（与本地 `.venv` 保持一致即可）
- MySQL 8.0+

## 目录结构

```text
campus-course-agent/
├── sql/
│   └── backend.sql          # 用户表结构 + 演示账号
├── backend/                 # FastAPI
│   ├── app/
│   │   ├── api/             # 路由
│   │   ├── services/        # 业务逻辑
│   │   ├── models/          # ORM
│   │   ├── schemas/         # 请求/响应模型
│   │   ├── common/          # 统一返回、异常
│   │   ├── dependencies/    # JWT 依赖
│   │   └── utils/
│   ├── uploads/             # 上传文件目录
│   ├── requirements.txt
│   ├── .env.example
│   └── .env                 # 本地配置（勿提交真实密钥）
├── frontend/                # Vue3
│   ├── src/
│   │   ├── api/
│   │   ├── views/
│   │   ├── layouts/
│   │   └── utils/
│   └── .env.development
├── docs/
│   └── 课程大纲.md
└── README.md
```

## 1. 准备数据库

先在 MySQL 中创建空库（库名可自定，需与 `.env` 一致），例如：

```sql
CREATE DATABASE backend DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

可导入仓库自带的初始化脚本（只创建用户表，不包含账号）：

```powershell
mysql -u root -p backend < sql/backend.sql
```

也可用 Navicat、DBeaver、MySQL Workbench 等工具打开 `sql/backend.sql` 执行。

说明：

- 为保护隐私，仓库不包含账号、密码散列、上传文件或课程资料。
- 后端启动时仍有 `Base.metadata.create_all`；若表已由 SQL 建好，不会覆盖已有数据
- SQL 脚本不会写入演示用户；已有表的结构变更需另行迁移。

## 2. 启动后端

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

在 `backend` 目录创建或编辑 `.env`：

```env
DATABASE_URL=mysql+pymysql://用户名:密码@127.0.0.1:3306/backend
JWT_SECRET_KEY=请换成足够长的随机字符串
JWT_EXPIRE_HOURS=24
JWT_ALGORITHM=HS256
```

确认 MySQL 已运行，在 `backend` 目录分别打开两个终端。终端 A 启动 FastAPI：

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

终端 B 启动 FastMCP：

```powershell
$env:PYTHONPATH = "."
.\.venv\Scripts\python.exe mcp_server.py
```

AI 对话需要在 `.env` 中配置 `LLM_BASE_URL`、`LLM_API_KEY` 和 `LLM_MODEL_NAME`，可参考 `backend/.env.example`。模型通过远端 API 调用，无需启动本地模型；修改 `.env` 后请重启 FastAPI。

浏览器访问：

- 健康检查：<http://127.0.0.1:8000/>
- 接口文档：<http://127.0.0.1:8000/docs>



VsCode Python相关的配置，搜索 打开  settings.json，设置文件保存格式化和自动导入：

```json
{
  "python.analysis.typeCheckingMode": "off",
  "redhat.telemetry.enabled": true,
  "python.analysis.autoImportCompletions": true,
  "python.languageServer": "Pylance",
  "python.analysis.extraPaths": ["./backend"],
  "editor.quickSuggestions": {
      "other": true,
      "comments": false,
      "strings": false
  },
  "[python]": {
    "editor.codeActionsOnSave": {
      "source.organizeImports": "explicit",
      "source.fixAll": "explicit"
    },
    "editor.defaultFormatter": "ms-python.black-formatter"
  },
}
```



## 3. 启动前端

```powershell
cd frontend
npm install
npm run dev
```

开发地址一般为 <http://127.0.0.1:5173>。

`frontend/.env.development` 默认：

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

开发模式下，Vite 已将 `/api`、`/uploads` 代理到 `127.0.0.1:8000`，一般无需改前端代理配置。



VsCode配置，搜索 打开  settings.json，设置文件保存格式化：

```json
{
  "editor.formatOnSave": true,
  "editor.formatOnPaste": true,
 "[vue]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  },
  "[javascript]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  },
  "[json]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  },
}
```



## 4. 创建账号与管理员

通过注册页面创建学生账号。首次配置管理员时，在可信环境中将自己注册的用户角色改为 `admin`；请先确认数据库及账号正确。不要使用演示密码部署服务。

```sql
UPDATE users SET role = 'admin' WHERE username = '替换为你自己的账号';
```

## 5. 冒烟检查

登录后检查课表、课程资料检索和学习计划；管理员可通过文档管理上传资料并入库。

## 常见问题

| 现象 | 排查 |
| --- | --- |
| 后端启动报数据库连接错误 | 确认 MySQL 已启动、库已创建、`.env` 中 `DATABASE_URL` 账号密码正确 |
| 前端登录后接口 401 | 确认后端已启动；浏览器本地是否仍有过期 token，可清站点数据后重登 |
| 注册后没有「用户管理」 | 新用户默认是 `student`；请按照上面的步骤配置管理员 |
| 上传头像失败 | 确认 `backend/uploads` 可写；文件类型在后端允许扩展名列表内 |
| 导入异常 / 应用起不来 | 先看启动终端完整报错；确认在 `backend` 目录、虚拟环境已激活，且依赖已按 `requirements.txt` 安装 |

## 说明

- 请勿把含真实密码的 `.env` 提交到公开仓库；对外分享时使用占位配置
- 课表与学习计划按当前用户隔离；共享课程资料需要管理员上传并入库。
