"""
员工绩效管理系统 - 主入口

启动命令：streamlit run app.py
"""

import streamlit as st

# 全局页面配置（必须是第一个 streamlit 调用）
st.set_page_config(
    page_title="员工绩效管理系统",
    page_icon="📊",
    layout="wide",
)

import database as db
from pages import add_record, view_list, search, statistics


def main():
    # ---- 数据库初始化 ----
    db.init_db()

    # ---- 侧边栏导航 ----
    with st.sidebar:
        st.title("📊 绩效管理系统")
        st.divider()

        page = st.selectbox(
            "导航菜单",
            options=["添加记录", "查看列表", "查询人员", "分类统计"],
            index=0,
        )

        st.divider()
        st.caption("数据存储在本地 SQLite 数据库")

    # ---- 页面分发 ----
    if page == "添加记录":
        add_record.show()
    elif page == "查看列表":
        view_list.show()
    elif page == "查询人员":
        search.show()
    elif page == "分类统计":
        statistics.show()


if __name__ == "__main__":
    main()
