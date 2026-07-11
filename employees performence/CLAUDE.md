# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

员工绩效管理系统 — 基于 Python Streamlit + SQLite3 的 Web 应用，用于录入、查询、统计员工绩效考核数据。

## 常用命令

```bash
# 安装依赖
pip install -r requirements.txt

# 启动开发服务器（默认 http://localhost:8501）
streamlit run app.py

# 指定端口启动
streamlit run app.py --server.port 8502
```

## 项目结构

```
├── app.py                  # 入口：页面配置 + 侧边栏导航 + 页面分发
├── database.py             # 数据库层：建表、连接、所有 CRUD 操作
├── pages/
│   ├── add_record.py       # 页1：表单录入绩效记录
│   ├── view_list.py        # 页2：按年份筛选查看列表
│   ├── search.py           # 页3：按姓名/ID 模糊搜索
│   └── statistics.py       # 页4：分数段柱状图 + 统计表
├── requirements.txt        # 唯一依赖：streamlit
└── data/
    └── performance.db      # SQLite 数据库文件（自动生成，勿手动编辑）
```

## 架构设计

### 分层原则

- **database.py** — 纯数据层，不依赖 Streamlit。所有 SQLite 操作（建表、增删改查）集中在此，页面模块通过函数调用获取数据。
- **pages/*.py** — 每个文件导出一个 `show()` 函数，负责当前页面的 UI 渲染和交互逻辑。页面之间独立，互不引用。
- **app.py** — 唯一的入口文件。负责 `st.set_page_config`（必须在最前面）、侧边栏导航、调用对应页面的 `show()`。

### 数据库设计

两张表，以 `employee_id` 关联：

```
employees (employee_id, name, department)
performances (employee_id, year, score, evaluation, created_at)
```

- `performances.employee_id + year` 有 UNIQUE 约束，同一员工同一年度只能有一条记录
- 录入时若员工不存在，自动创建 employee 记录（upsert 模式）
- 部门预设值：业务 / 研发 / 人力

### 数据流

```
用户操作 → Streamlit 控件值变化 → 页面 show() 函数 → database.py 函数 → SQLite
                                                                          ↓
浏览器渲染 ← st.dataframe / st.bar_chart 等 ← 返回 dict/list ← 查询结果
```

## 代码约定

- 数据库查询结果使用 `sqlite3.Row`（字典式访问 `row["column"]`）
- 所有 SQL 查询使用参数化（`?` 占位符）防止注入
- 页面模块只导出一个 `show()` 函数，入口统一为 `pages.xxx.show()`
- Streamlit 每次交互都会重新执行整个脚本，每个页面函数内自行获取数据库连接并在函数结束前关闭
- 中文 UI 文案，英文代码标识符

## 预设部门

业务、研发、人力（在 `pages/add_record.py` 的 selectbox 中定义）

## 预设分数段

不合格 (0-59)、合格 (60-69)、中等 (70-79)、良好 (80-89)、优秀 (90-100)

定义位置：`database.py` 的 `get_score_stats()` 函数。
