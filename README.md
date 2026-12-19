# 张家界智慧旅游网站

基于 Python Flask + MySQL 的张家界旅游信息网站，覆盖首页、景点列表、景点详情、我的收藏、登录、注册、个人中心、修改密码、天气、关于我们 10 个页面，划分为用户、景点、收藏 3 大业务模块：首页展示 6 个热门景点，列表支持关键词搜索、最低评分、价格区间 3 类筛选与每页 9 条分页，详情页提供 4 个评分最高的相关推荐。

## 功能特性

网站包含 10 个页面与用户、景点、收藏 3 大业务模块：

- **用户系统（4 项流程）**
  - 用户注册（用户名/邮箱唯一性校验，密码长度至少 6 位）
  - 用户登录 / 登出（Flask-Login 会话管理，密码使用 Werkzeug 哈希存储）
  - 个人中心（展示用户基本信息）
  - 修改密码（校验原密码、新密码长度及两次输入一致性）
  - 预留角色字段 `role`（`user` / `admin`）
- **景点模块（3 类筛选 + 每页 9 条分页）**
  - 首页展示前 6 个热门景点（名称、地址、描述、评分、价格、图片）
  - 景点列表分页（每页 9 条）
  - 多条件筛选：关键词搜索（名称/描述/地址）、最低评分、价格区间
  - 景点详情页：详情展示 + 已收藏状态 + 相关推荐（排除当前景点，取评分最高的 4 个景点）
- **收藏功能**
  - 登录用户收藏 / 取消收藏景点，并可在收藏列表查看已收藏景点
  - 复合主键 + 唯一约束防止重复收藏
- **其他页面**
  - 天气页面（当前为模板演示数据，未接入实时天气 API）
  - 关于我们页面
- **前端界面**
  - 基于 Bootstrap 5 + Font Awesome 的响应式布局
  - 自定义样式与卡片悬停动画

## 技术栈

| 类别 | 技术 |
| --- | --- |
| 后端框架 | Python / Flask |
| ORM | Flask-SQLAlchemy |
| 认证 | Flask-Login + Werkzeug 密码哈希 |
| 数据库 | MySQL（PyMySQL 驱动） |
| 前端 | Jinja2 模板 + Bootstrap 5 + Font Awesome |

### 主要依赖

```text
Flask
Flask-SQLAlchemy
Flask-Login
PyMySQL
Werkzeug（随 Flask 安装）
cryptography（MySQL 8 默认认证方式通常需要）
```

## 项目结构

```text
zjj_travel/
├── app/
│   ├── __init__.py            # 应用工厂、数据库与登录管理器初始化
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py            # User 用户模型
│   │   ├── attraction.py      # Attraction 景点模型
│   │   └── favorite.py        # Favorite 收藏模型
│   ├── routes/
│   │   ├── __init__.py
│   │   └── main.py            # 所有路由视图函数（蓝本 main）
│   ├── static/
│   │   ├── css/               # Bootstrap、Font Awesome、自定义样式
│   │   ├── js/                # Bootstrap 脚本、main.js
│   │   └── images/            # 景点与页面图片
│   └── templates/             # Jinja2 页面模板
├── config.py                  # 应用配置（数据库、密钥等）
├── run.py                     # 应用启动入口
└── test_register.py           # 数据库连接与用户创建测试脚本
```

## 快速开始

### 1. 环境要求

- Python 3.8+
- MySQL 5.7+ / 8.0+

### 2. 安装依赖

```bash
pip install flask flask-sqlalchemy flask-login pymysql cryptography
```

### 3. 创建数据库

在 MySQL 中创建数据库（默认库名为 `zjj_travel_db`）：

```sql
CREATE DATABASE zjj_travel_db DEFAULT CHARACTER SET utf8mb4;
```

### 4. 配置数据库连接

默认配置位于 `config.py`：

```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:123456@localhost:3306/zjj_travel_db'
```

可通过环境变量覆盖：

| 环境变量 | 说明 | 默认值 |
| --- | --- | --- |
| `DATABASE_URL` | SQLAlchemy 数据库连接串 | `mysql+pymysql://root:123456@localhost:3306/zjj_travel_db` |
| `SECRET_KEY` | Flask 会话密钥 | `zhangjiajie-travel-secret-key`（仅用于开发） |

PowerShell 示例：

```powershell
$env:DATABASE_URL = "mysql+pymysql://root:你的密码@localhost:3306/zjj_travel_db"
$env:SECRET_KEY = "your-secret-key"
```

### 5. 初始化数据表

应用启动时会自动调用 `db.create_all()` 创建 `users`、`attraction`、`favorites` 三张表（若不存在）。

> 注意：`attraction` 表中的景点数据需要自行导入，例如通过 SQL 或数据库工具插入景点记录，否则首页和列表页将无数据显示。景点图片可配置为本地 `/static/images/...` 路径或外部图片链接。

### 6. 启动应用

```bash
python run.py
```

浏览器访问：<http://localhost:5000>

默认以开发模式运行（`host='0.0.0.0'`、`port=5000`、`debug=True`）。

## 数据模型

### User（表 `users`）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | Integer | 主键 |
| `username` | String(80) | 用户名，唯一、非空 |
| `email` | String(120) | 邮箱，唯一、非空 |
| `password_hash` | String(128) | 密码哈希 |
| `role` | String(20) | 角色，默认 `user` |
| `created_at` | DateTime | 创建时间 |

### Attraction（表 `attraction`）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | Integer | 主键，自增 |
| `name` | String(100) | 景点名称，非空 |
| `address` | String(200) | 景点地址，非空 |
| `description` | Text | 景点描述 |
| `price` | Numeric(10,2) | 门票价格，默认 0.00 |
| `score` | Numeric(3,1) | 景点评分，默认 0.0 |
| `image_url` | String(300) | 图片链接 |
| `create_time` | DateTime | 创建时间 |

### Favorite（表 `favorites`）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `user_id` | Integer | 外键 `users.id`，复合主键 |
| `attraction_id` | Integer | 外键 `attraction.id`，复合主键 |
| `created_at` | DateTime | 收藏时间 |

## 路由一览

| 方法 | 路径 | 登录要求 | 说明 |
| --- | --- | --- | --- |
| GET | `/` | 否 | 首页，展示前 6 个景点 |
| GET/POST | `/login` | 否 | 登录 |
| GET/POST | `/register` | 否 | 注册 |
| GET | `/logout` | — | 当前实现仅重定向至登录页，未清除会话 |
| GET | `/profile` | 是 | 个人中心 |
| GET/POST | `/change_password` | 是 | 修改密码 |
| GET | `/attractions` | 否 | 景点列表（搜索、筛选、分页） |
| GET | `/attraction/<id>` | 否 | 景点详情与相关推荐 |
| POST | `/add_favorite/<attraction_id>` | 是 | 收藏景点 |
| POST | `/remove_favorite/<attraction_id>` | 是 | 取消收藏 |
| GET | `/favorites` | 是 | 我的收藏 |
| GET | `/weather` | 否 | 天气页面 |
| GET | `/about` | 否 | 关于我们 |

景点列表支持的查询参数：`search`（关键词）、`min_score`（最低评分）、`min_price` / `max_price`（价格区间）、`page`（页码）。

## 测试脚本

`test_register.py` 用于验证数据库连接、创建数据表，并可按需创建测试用户：

```bash
# 仅测试数据库连接
python test_register.py

# 同时创建测试用户（用户名 邮箱 密码）
python test_register.py testuser test@example.com 123456
```

## 说明与待完善项

- 天气页面目前使用模板内的静态演示数据，尚未接入真实天气 API。
- `/logout` 路由尚未调用 `logout_user()` 清除登录状态，可按需补充。
- 景点列表接口接收 `category` 参数，但 `Attraction` 模型无分类字段，当前未参与筛选。
- `run.py` 开启了 `debug=True`，部署到生产环境前请关闭调试模式并配置强随机 `SECRET_KEY`。
- 默认数据库账号密码为开发示例值，实际使用请通过环境变量配置。
