from io import BytesIO

import pandas as pd
import streamlit as st

from allocator import allocate_hours, load_employees
from export import COLUMNS, save_to_excel

st.set_page_config(page_title="Shift Budget Allocator", layout="wide")
st.title("Shift Budget Allocator")
st.write(
    "Split the weekly store-hours budget fairly between employees. "
    "Fixed roles keep their contract hours, the rest is shared by contract size, "
    "respecting maximum hours and days off."
)

# ---- Input: employee list -------------------------------------------------
uploaded = st.sidebar.file_uploader("Employee list (Excel)", type="xlsx")
if uploaded is not None:
    staff = load_employees(uploaded)
else:
    st.sidebar.caption("No file uploaded, using the example data.")
    staff = load_employees("example_inputs.xlsx")

# ---- Input: budget ----------------------------------------------------------
budget = st.sidebar.number_input(
    "Weekly budget (hours)", min_value=0.0, value=320.0, step=0.5
)
compare = st.sidebar.checkbox("Compare with a second budget")
if compare:
    budget_b = st.sidebar.number_input(
        "Second budget (hours)", min_value=0.0, value=290.0, step=0.5
    )

# ---- This week's changes ------------------------------------------------------
st.subheader("This week")
st.caption("Change days off or max hours here for this week only. The file is not changed.")
staff = st.data_editor(
    staff[["Name", "Role", "Contract_Hours", "Max_Hours", "Days_Off"]],
    hide_index=True,
    height=600,
    disabled=["Name", "Role", "Contract_Hours"],
    column_config={
        "Days_Off": st.column_config.NumberColumn(min_value=0, max_value=6, step=1),
        "Max_Hours": st.column_config.NumberColumn(min_value=0, step=0.5),
    },
)

# ---- Calculation ----------------------------------------------------------------
try:
    result = allocate_hours(staff, budget)
except ValueError as error:
    st.error(error)
    st.stop()

total = result["Allocated_Hours"].sum()
unused = budget - total
at_limit = result[result["At_Limit"]]
off_all_week = result[result["Days_Off"] >= 6]

# ---- Summary -------------------------------------------------------------------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Budget", f"{budget:g} h")
col2.metric("Allocated", f"{total:g} h")
col3.metric("Not allocated", f"{unused:g} h")
col4.metric("At their maximum", len(at_limit))

if unused > 0.5:
    st.warning(
        f"{unused:g} hours can't be given out because everyone who is "
        "available has reached their maximum."
    )
if len(off_all_week) > 0:
    st.info(f"Off all week: {', '.join(off_all_week['Name'])}")

# ---- Result table and chart --------------------------------------------------------
st.subheader("Suggested allocation")
st.dataframe(result[COLUMNS], hide_index=True, height=600)

st.subheader("Contract vs. allocated hours")
chart_data = result.set_index("Name")[["Contract_Hours", "Allocated_Hours"]]
st.bar_chart(
    chart_data,
    horizontal=True,
    stack=False,
    sort=False,  # keep the same order as the table
    color=["#257de0", "#f47230"],
    y_label="Hours",
    height=600,
)

# ---- Download ---------------------------------------------------------------------
excel_file = BytesIO()
save_to_excel(result, excel_file)
st.download_button(
    "Download as Excel",
    data=excel_file.getvalue(),
    file_name="allocation.xlsx",
)

# ---- Scenario comparison -----------------------------------------------------------
if compare:
    st.subheader(f"What changes with {budget_b:g} h instead of {budget:g} h?")
    try:
        result_b = allocate_hours(staff, budget_b)
    except ValueError as error:
        st.error(error)
        st.stop()

    comparison = pd.DataFrame({
        "Name": result["Name"],
        f"{budget:g} h budget": result["Allocated_Hours"],
        f"{budget_b:g} h budget": result_b["Allocated_Hours"],
    })
    comparison["Difference"] = (
        comparison[f"{budget_b:g} h budget"] - comparison[f"{budget:g} h budget"]
    )
    st.dataframe(comparison, hide_index=True, height=600)