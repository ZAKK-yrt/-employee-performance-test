"""
页4：分类统计
按分数段统计人数，展示柱状图和汇总表。
"""

import streamlit as st
import pandas as pd
import database as db


def show():
    st.header("分类统计")

    # ---- 年份筛选 ----
    years = db.get_all_years()

    if not years:
        st.info("📋 暂无任何绩效记录，请先在「添加记录」页面录入数据。")
        return

    year_options = ["全部"] + [str(y) for y in years]
    selected = st.selectbox("筛选年份", options=year_options, index=0)

    # ---- 查询统计 ----
    year = None if selected == "全部" else int(selected)
    stats = db.get_score_stats(year=year)

    # ---- 汇总指标 ----
    total = sum(item["人数"] for item in stats)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("总记录数", total)
    with col2:
        excellent = stats[4]["人数"]
        st.metric("优秀 (90-100)", excellent)
    with col3:
        good = stats[3]["人数"] + stats[2]["人数"]
        st.metric("良好+中等", good)
    with col4:
        low = stats[1]["人数"] + stats[0]["人数"]
        st.metric("待改进", low)

    st.divider()

    # ---- 柱状图 ----
    st.subheader("分数段分布")

    chart_df = pd.DataFrame({
        "分数段": [
            "不合格\n(0-59)", "合格\n(60-69)", "中等\n(70-79)",
            "良好\n(80-89)", "优秀\n(90-100)"
        ],
        "人数": [item["人数"] for item in stats],
    })
    chart_df = chart_df.set_index("分数段")

    st.bar_chart(chart_df, use_container_width=True)

    # ---- 统计表 ----
    st.subheader("统计明细")

    summary_df = pd.DataFrame(stats)
    summary_df = summary_df.rename(columns={
        "区间": "评分区间",
        "人数": "人数",
        "占比": "占比",
    })

    st.dataframe(
        summary_df,
        use_container_width=True,
        hide_index=True,
    )
