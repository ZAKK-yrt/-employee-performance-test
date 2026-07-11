"""
页3：查询人员
输入人员ID或姓名，模糊搜索并展示匹配记录。
"""

import streamlit as st
import database as db


def show():
    st.header("查询人员")

    keyword = st.text_input(
        "输入人员ID或姓名",
        placeholder="例如：EMP001 或 张三",
    )

    if not keyword.strip():
        st.info("👆 请在上方输入框输入人员ID或姓名开始查询。")
        return

    # ---- 搜索 ----
    records = db.search_employee(keyword.strip())

    if not records:
        st.warning(f"未找到与「{keyword.strip()}」匹配的记录。")
        return

    # ---- 结果展示 ----
    st.caption(f"找到 {len(records)} 条匹配记录")

    table_data = []
    for r in records:
        table_data.append({
            "人员ID": r["employee_id"],
            "姓名": r["name"],
            "部门": r["department"],
            "考核年份": r["year"],
            "绩效打分": r["score"],
            "绩效评价": r["evaluation"],
        })

    st.dataframe(
        table_data,
        use_container_width=True,
        hide_index=True,
        column_config={
            "绩效打分": st.column_config.ProgressColumn(
                "绩效打分",
                min_value=0,
                max_value=100,
                format="%d分",
            ),
        },
    )
