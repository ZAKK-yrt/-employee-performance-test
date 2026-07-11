"""
数据库层：建表、连接管理、所有增删改查操作。

所有与SQLite的交互都集中在这个文件中，
页面模块只调用这里的函数，不直接操作数据库。
"""

import sqlite3
from pathlib import Path

# --- 路径配置 ---
DB_DIR = Path(__file__).parent / "data"
DB_PATH = DB_DIR / "performance.db"


def init_db():
    """初始化数据库：创建 data 目录和所有表（如果不存在）。"""
    DB_DIR.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA journal_mode=WAL")  # 更好的并发支持
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS employees (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id TEXT    UNIQUE NOT NULL,
            name        TEXT    NOT NULL,
            department  TEXT    NOT NULL
        );

        CREATE TABLE IF NOT EXISTS performances (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id TEXT    NOT NULL,
            year        INTEGER NOT NULL,
            score       REAL    NOT NULL CHECK(score >= 0 AND score <= 100),
            evaluation  TEXT    DEFAULT '',
            created_at  TEXT    DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (employee_id) REFERENCES employees(employee_id),
            UNIQUE(employee_id, year)
        );
    """)
    conn.commit()
    conn.close()


def get_connection():
    """获取数据库连接，返回支持字典式访问的连接对象。"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row  # 查询结果可以用 row['column_name'] 访问
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


# ======================== 员工操作 ========================

def upsert_employee(employee_id: str, name: str, department: str):
    """
    插入或更新员工信息。
    如果 employee_id 已存在则更新姓名和部门，否则插入新记录。
    """
    conn = get_connection()
    try:
        cur = conn.execute(
            "SELECT id FROM employees WHERE employee_id = ?",
            (employee_id,)
        )
        if cur.fetchone():
            conn.execute(
                "UPDATE employees SET name = ?, department = ? WHERE employee_id = ?",
                (name, department, employee_id)
            )
        else:
            conn.execute(
                "INSERT INTO employees (employee_id, name, department) VALUES (?, ?, ?)",
                (employee_id, name, department)
            )
        conn.commit()
    finally:
        conn.close()


# ======================== 绩效记录操作 ========================

def add_performance(employee_id: str, year: int, score: float,
                    evaluation: str) -> tuple[bool, str]:
    """
    添加一条绩效记录。
    返回 (成功标志, 消息文本)。
    失败原因可能是：同一员工同一年度已有记录（UNIQUE约束）。
    """
    conn = get_connection()
    try:
        conn.execute(
            """INSERT INTO performances (employee_id, year, score, evaluation)
               VALUES (?, ?, ?, ?)""",
            (employee_id, year, score, evaluation)
        )
        conn.commit()
        return True, "记录添加成功"
    except sqlite3.IntegrityError:
        return False, f"该员工 {year} 年度的绩效记录已存在"
    finally:
        conn.close()


def get_all_years() -> list[int]:
    """返回数据库中所有有记录的年份（降序）。"""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT DISTINCT year FROM performances ORDER BY year DESC"
        ).fetchall()
        return [row["year"] for row in rows]
    finally:
        conn.close()


def get_records_by_year(year: int | None = None) -> list[dict]:
    """
    查询绩效记录，可选择按年份过滤。
    year 为 None 时返回全部记录。
    返回字典列表，方便 Streamlit 表格直接使用。
    """
    conn = get_connection()
    try:
        if year is None:
            rows = conn.execute("""
                SELECT e.employee_id, e.name, e.department,
                       p.year, p.score, p.evaluation, p.created_at
                FROM performances p
                JOIN employees e ON e.employee_id = p.employee_id
                ORDER BY p.year DESC, p.score DESC
            """).fetchall()
        else:
            rows = conn.execute("""
                SELECT e.employee_id, e.name, e.department,
                       p.year, p.score, p.evaluation, p.created_at
                FROM performances p
                JOIN employees e ON e.employee_id = p.employee_id
                WHERE p.year = ?
                ORDER BY p.score DESC
            """, (year,)).fetchall()

        return [dict(row) for row in rows]
    finally:
        conn.close()


def search_employee(keyword: str) -> list[dict]:
    """
    按人员ID或姓名模糊搜索。
    keyword 同时匹配 employee_id 和 name（LIKE %keyword%）。
    """
    conn = get_connection()
    try:
        like = f"%{keyword}%"
        rows = conn.execute("""
            SELECT e.employee_id, e.name, e.department,
                   p.year, p.score, p.evaluation, p.created_at
            FROM performances p
            JOIN employees e ON e.employee_id = p.employee_id
            WHERE e.employee_id LIKE ? OR e.name LIKE ?
            ORDER BY p.year DESC, p.score DESC
        """, (like, like)).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_score_stats(year: int | None = None) -> list[dict]:
    """
    按分数段统计人数。
    返回每个分数段的名称和人数，用于柱状图和统计表。

    分数段划分：
        不合格：0–59
        合格：  60–69
        中等：  70–79
        良好：  80–89
        优秀：  90–100
    """
    conn = get_connection()
    try:
        if year is None:
            rows = conn.execute(
                "SELECT score FROM performances"
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT score FROM performances WHERE year = ?",
                (year,)
            ).fetchall()

        scores = [row["score"] for row in rows]

        # 初始化各分数段计数
        range_labels = ["不合格 (0-59)", "合格 (60-69)", "中等 (70-79)",
                        "良好 (80-89)", "优秀 (90-100)"]
        counts = [0] * 5

        for s in scores:
            if s <= 59:
                counts[0] += 1
            elif s <= 69:
                counts[1] += 1
            elif s <= 79:
                counts[2] += 1
            elif s <= 89:
                counts[3] += 1
            else:
                counts[4] += 1

        total = len(scores)
        return [
            {
                "区间": label,
                "人数": count,
                "占比": f"{count / total * 100:.1f}%" if total > 0 else "0%"
            }
            for label, count in zip(range_labels, counts)
        ]
    finally:
        conn.close()
