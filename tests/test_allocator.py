import pandas as pd
import pytest

from allocator import allocate_hours, load_employees, round_to_half_hours


def make_staff(contract_hours, max_hours=None, days_off=None, roles=None):
    """Build a small employee table for a test."""
    n = len(contract_hours)
    return pd.DataFrame({
        "Name": [f"Person {i}" for i in range(n)],
        "Role": roles or ["Sales Associate"] * n,
        "Contract_Hours": contract_hours,
        "Max_Hours": max_hours or [None] * n,
        "Days_Off": days_off or [0] * n,
    })


def test_rounding_keeps_the_total():
    exact = pd.Series([1.3, 1.3, 1.4])
    rounded = round_to_half_hours(exact, 4.0)

    assert rounded.sum() == 4.0
    assert rounded[2] == 1.5


@pytest.mark.parametrize("budget", [100, 101.5, 97, 123.5])
def test_whole_budget_is_used(budget):
    df = make_staff([30, 25, 20, 15, 12])
    result = allocate_hours(df, budget)

    assert result["Allocated_Hours"].sum() == budget


def test_hours_are_whole_or_half():
    df = make_staff([30, 25, 20, 15, 12])
    result = allocate_hours(df, 97)

    assert ((result["Allocated_Hours"] * 2) % 1 == 0).all()


def test_max_hours_are_respected_and_surplus_goes_to_others():
    # A student with max 20 h and two colleagues without a limit
    df = make_staff([20, 20, 20], max_hours=[20, None, None])
    result = allocate_hours(df, 90)

    assert result.loc[0, "Allocated_Hours"] == 20
    assert result.loc[0, "At_Limit"]
    assert result.loc[1, "Allocated_Hours"] == 35
    assert result.loc[2, "Allocated_Hours"] == 35


def test_hours_stay_unused_when_everyone_is_at_the_limit():
    df = make_staff([20, 20], max_hours=[20, 20])
    result = allocate_hours(df, 60)

    assert result["Allocated_Hours"].sum() == 40


def test_person_off_all_week_gets_nothing():
    df = make_staff([20, 20], days_off=[6, 0])
    result = allocate_hours(df, 30)

    assert result.loc[0, "Allocated_Hours"] == 0
    assert not result.loc[0, "At_Limit"]
    assert result.loc[1, "Allocated_Hours"] == 30


def test_fixed_staff_keep_contract_hours():
    df = make_staff([40, 20, 20], roles=["Store Manager", "Cashier", "Cashier"])
    result = allocate_hours(df, 100)

    manager = result[result["Role"] == "Store Manager"]
    assert manager["Allocated_Hours"].iloc[0] == 40


def test_budget_below_fixed_hours_raises_error():
    df = make_staff([40, 20], roles=["Store Manager", "Cashier"])

    with pytest.raises(ValueError):
        allocate_hours(df, 30)


def test_old_excel_files_without_optional_columns_still_load(tmp_path):
    file_path = tmp_path / "old_inputs.xlsx"
    pd.DataFrame({
        "Name": ["Alex", "Nina"],
        "Role": ["Store Manager", "Cashier"],
        "Contract_Hours": [40, 20],
    }).to_excel(file_path, index=False)

    df = load_employees(file_path)

    assert df["Max_Hours"].isna().all()
    assert (df["Days_Off"] == 0).all()