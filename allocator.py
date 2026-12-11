import pandas as pd
import numpy as np

FIXED_ROLES = ["Store Manager", "mini job"]
LEGAL_MAX_HOURS = 48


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
    df_fixed = df[df["Role"].isin(fixed_roles)].copy()
    df_variable = df[~df["Role"].isin(fixed_roles)].copy()

    # Fixed staff keep their contract hours
    total_fixed_hours = df_fixed["Contract_Hours"].sum()
    remaining_budget = total_budget - total_fixed_hours

    if remaining_budget < 0:
        raise ValueError(
            f"The budget is too low to cover the fixed staff "
            f"({total_fixed_hours} hrs needed)."
        )

    if len(df_variable) == 0:
        raise ValueError("No variable employees found.")

    total_variable_contract_hours = df_variable["Contract_Hours"].sum()
    if total_variable_contract_hours <= 0:
        raise ValueError("Variable staff have no valid contract hours.")

        # Proportional share of the remaining budget, respecting Max_Hours
    max_hours = df_variable["Max_Hours"].fillna(LEGAL_MAX_HOURS)
    exact_hours, capped = share_with_limits(
        remaining_budget, df_variable["Contract_Hours"], max_hours
    )

    # Capped people get exactly their maximum, the others are rounded
    df_variable["Allocated_Hours"] = exact_hours
    open_hours = exact_hours[~capped]
    df_variable.loc[~capped, "Allocated_Hours"] = round_to_half_hours(
        open_hours, open_hours.sum()
    )
    df_variable["At_Limit"] = capped

    df_fixed["Allocated_Hours"] = df_fixed["Contract_Hours"]
    df_fixed["At_Limit"] = False

    return pd.concat([df_fixed, df_variable], ignore_index=True)