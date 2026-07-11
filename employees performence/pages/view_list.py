"""
页2：查看列表
按年份筛选，表格展示所有绩效记录。
"""

import streamlit as st
import database as db


def show():
    st.header("绩效记录列表")

    # ---- 年份筛选 ----
    years = db.get_all_years()

    if not years:
        st.info("📋 暂无任何绩效记录，请先在「添加记录」页面录入数据。")
        return

    year_options = ["全部"] + [str(y) for y in years]
    selected = st.selectbox("筛选年份", options=year_options, index=0)

    # ---- 查询数据 ----
    if selected == "全部":
        records = db.get_records_by_year()
    else:
        records = db.get_records_by_year(year=int(selected))

    if not records:
        st.info(f"📋 {selected}年暂无绩效记录。")
        return

    # ---- 表格展示 ----
    st.caption(f"共 {len(records)} 条记录")

    # 为表格整理列名和顺序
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
