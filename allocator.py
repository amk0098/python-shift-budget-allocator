import pandas as pd
import numpy as np

FIXED_ROLES = ["Store Manager", "mini job"]
LEGAL_MAX_HOURS = 48
WORK_DAYS = 6


def load_employees(file_path):
    """Read the Excel file and drop rows that can't be used."""
    df = pd.read_excel(file_path)
    df = df.dropna(subset=["Name", "Role"])

    df["Contract_Hours"] = pd.to_numeric(df["Contract_Hours"], errors="coerce")
    df = df.dropna(subset=["Contract_Hours"])
        # Max_Hours is optional. An empty cell means "only the legal limit".
    if "Max_Hours" not in df.columns:
        df["Max_Hours"] = np.nan
    df["Max_Hours"] = pd.to_numeric(df["Max_Hours"], errors="coerce")
    if "Days_Off" not in df.columns:
        df["Days_Off"] = 0
    df["Days_Off"] = pd.to_numeric(df["Days_Off"], errors="coerce").fillna(0)
    df["Days_Off"] = df["Days_Off"].clip(0, WORK_DAYS)

    return df


def round_to_half_hours(exact_hours, total):
    """Round hours down to .0 or .5, then hand out the leftover
    half hours to the people who lost the most by rounding."""
    rounded = np.floor(exact_hours * 2) / 2

    leftover = total - rounded.sum()
    half_hours_left = int(round(leftover, 2) // 0.5)

    rounding_loss = exact_hours - rounded
    biggest_losers = rounding_loss.sort_values(ascending=False).index[:half_hours_left]
    rounded[biggest_losers] += 0.5

    return rounded


def share_with_limits(budget, contract_hours, max_hours):
    """Split the budget by contract hours, but never give anyone
    more than their Max_Hours. Extra hours go to the others."""
    exact_hours = pd.Series(0.0, index=contract_hours.index)
    capped = pd.Series(False, index=contract_hours.index)
    budget_left = budget

    while not capped.all():
        still_open = ~capped
        share = (
            budget_left
            * contract_hours[still_open]
            / contract_hours[still_open].sum()
        )

        too_much = share >= max_hours[still_open]
        if not too_much.any():
            exact_hours[still_open] = share
            break

        # Give these people their maximum and split the rest again
        hit_limit = too_much[too_much].index
        exact_hours[hit_limit] = max_hours[hit_limit]
        capped[hit_limit] = True
        budget_left -= max_hours[hit_limit].sum()

    return exact_hours, capped

def allocate_hours(df, total_budget, fixed_roles=FIXED_ROLES):
    """Return a table with Allocated_Hours for every employee.
    Raises ValueError if the budget can't be split."""
    df = df.copy()
    df["Present"] = (WORK_DAYS - df["Days_Off"]) / WORK_DAYS
    df_fixed = df[df["Role"].isin(fixed_roles)].copy()
    df_variable = df[~df["Role"].isin(fixed_roles)].copy()

    # Fixed staff keep their contract hours unless day off
    df_fixed["Allocated_Hours"] = (
        np.floor(df_fixed["Contract_Hours"] * df_fixed["Present"] * 2) / 2
    )
    total_fixed_hours = df_fixed["Allocated_Hours"].sum()
    remaining_budget = total_budget - total_fixed_hours

    if remaining_budget < 0:
        raise ValueError(
            f"The budget is too low to cover the fixed staff "
            f"({total_fixed_hours} hrs needed)."
        )

    if len(df_variable) == 0:
        raise ValueError("No variable employees found.")

        # Someone who is here 3 of 6 days counts with half their contract hours
    weights = df_variable["Contract_Hours"] * df_variable["Present"]
    if weights.sum() <= 0:
        raise ValueError("No variable staff are available this week.")
    max_hours = pd.to_numeric(df_variable["Max_Hours"], errors="coerce")
    max_hours = max_hours.fillna(LEGAL_MAX_HOURS)
    max_hours = np.floor(max_hours * df_variable["Present"] * 2) / 2
    exact_hours, capped = share_with_limits(remaining_budget, weights, max_hours)

    # Capped people get exactly their maximum, the others are rounded
    df_variable["Allocated_Hours"] = exact_hours
    open_hours = exact_hours[~capped]
    df_variable.loc[~capped, "Allocated_Hours"] = round_to_half_hours(
        open_hours, open_hours.sum()
    )
    df_variable["At_Limit"] = capped & (df_variable["Present"] > 0)
    df_fixed["At_Limit"] = False

    return pd.concat([df_fixed, df_variable], ignore_index=True)