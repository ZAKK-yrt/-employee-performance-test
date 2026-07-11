"""
页1：添加人员记录
表单包含人员ID、姓名、部门、年份、打分、评价。
"""

import streamlit as st
import database as db


def show():
    st.header("添加绩效记录")

    with st.form("add_form", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            employee_id = st.text_input(
                "人员ID",
                placeholder="例如：EMP001",
                help="员工的唯一编号"
            )
            name = st.text_input(
                "姓名",
                placeholder="请输入员工姓名"
            )
            department = st.selectbox(
                "部门",
                options=["业务", "研发", "人力"],
                index=0
            )

        with col2:
            year = st.number_input(
                "考核年份",
                min_value=2020,
                max_value=2030,
                value=2026,
                step=1
            )
            score = st.slider(
                "绩效打分",
                min_value=0,
                max_value=100,
                value=80,
                step=1,
                help="0-100分，分数越高绩效越好"
            )

        evaluation = st.text_area(
            "绩效评价",
            placeholder="请输入绩效评价内容……",
            height=120
        )

        submitted = st.form_submit_button("提交", type="primary", use_container_width=True)

    if submitted:
        # ---- 输入校验 ----
        errors = []
        if not employee_id.strip():
            errors.append("人员ID不能为空")
        if not name.strip():
            errors.append("姓名不能为空")
        if not evaluation.strip():
            errors.append("绩效评价不能为空")

        if errors:
            for err in errors:
                st.error(err)
            return

        # ---- 写入数据库 ----
        eid = employee_id.strip()
        nm = name.strip()
        ev = evaluation.strip()

        # 先写入/更新员工表
        db.upsert_employee(eid, nm, department)

        # 再写入绩效表
        success, msg = db.add_performance(eid, year, score, ev)

        if success:
            st.success(f"✅ {nm} 的 {year} 年度绩效记录已添加成功！")
            st.balloons()
        else:
            st.warning(f"⚠️ {msg}，请修改年份或到列表页查看已有记录。")
