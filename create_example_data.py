import pandas as pd
employees = [
    ["Alex", "Store Manager", 40, None],
    ["Maria", "Deputy Manager", 38, 40],
    ["Jonas", "Shift Leader", 30, 35],
    ["Lena", "Shift Leader", 25, None],
    ["Samira", "Sales Associate", 30, None],
    ["Tim", "Sales Associate", 25, 25],
    ["Nina", "Sales Associate", 20, 20],
    ["David", "Sales Associate", 20, 20],
    ["Sofia", "Sales Associate", 15, None],
    ["Elias", "Cashier", 20, 20],
    ["Mila", "Cashier", 15, None],
    ["Luca", "Cashier", 12, 15],
    ["Robin", "mini job", 10, None],
    ["Emma", "mini job", 10, None],
    ["Noah", "mini job", 8, None],
    ["Hannah", "mini job", 6, None],
]

df=pd.DataFrame(employees,columns=["Name","Role","Contract_Hours","Max_Hours"])
df.to_excel("example_inputs.xlsx", index=False)
print(f"Created example_inputs.xlsx with {len(df)} employees")