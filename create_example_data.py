import pandas as pd
# 16 made-up employees for a small retail store
employees = [
    ["Alex", "Store Manager", 40],
    ["Maria", "Deputy Manager", 38],
    ["Jonas", "Shift Leader", 30],
    ["Lena", "Shift Leader", 25],
    ["Samira", "Sales Associate", 30],
    ["Tim", "Sales Associate", 25],
    ["Nina", "Sales Associate", 20],
    ["David", "Sales Associate", 20],
    ["Sofia", "Sales Associate", 15],
    ["Elias", "Cashier", 20],
    ["Mila", "Cashier", 15],
    ["Luca", "Cashier", 12],
    ["Robin", "mini job", 10],
    ["Emma", "mini job", 10],
    ["Noah", "mini job", 8],
    ["Hannah", "mini job", 6],
]

df=pd.DataFrame(employees,columns=["Name","Role","Contract_Hours"])
df.to_excel("example_inputs.xlsx", index=False)
print(f"Created example_inputs.xlsx with {len(df)} employees")