import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

COLUMNS = [
    "Name", "Role", "Contract_Hours", "Max_Hours", "Days_Off",
    "Allocated_Hours", "At_Limit",
]

YELLOW = PatternFill(fill_type="solid", start_color="FFF2CC")
GREY = PatternFill(fill_type="solid", start_color="D9D9D9")


def save_to_excel(result, file):
    """Write the allocation as a formatted Excel sheet.
    Yellow rows reached their maximum, grey rows are off all week."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Allocation"

    # Header
    ws.append(COLUMNS)
    for cell in ws[1]:
        cell.font = Font(bold=True)

    # One row per employee
    for _, row in result.iterrows():
        values = []
        for column in COLUMNS:
            value = row[column]
            if column == "At_Limit":
                value = "yes" if value else ""
            elif pd.isna(value):
                value = ""
            values.append(value)
        ws.append(values)

        if row["Days_Off"] >= 6:
            fill = GREY
        elif row["At_Limit"]:
            fill = YELLOW
        else:
            fill = None

        if fill:
            for cell in ws[ws.max_row]:
                cell.fill = fill

    ws.append([
        "Total", "", result["Contract_Hours"].sum(), "", "",
        result["Allocated_Hours"].sum(), "",
    ])
    for cell in ws[ws.max_row]:
        cell.font = Font(bold=True)

    ws.append([])
    ws.append(["Yellow = reached maximum hours, grey = off all week"])

  
    for letter in "ABCDEFG":
        ws.column_dimensions[letter].width = 17
    ws.freeze_panes = "A2"

    wb.save(file)