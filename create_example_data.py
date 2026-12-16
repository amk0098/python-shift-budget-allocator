import pandas as pd
employees = [
    ["Alex", "Store Manager", 40, None, 0],
    ["Maria", "Deputy Manager", 38, 40, 0],
    ["Jonas", "Shift Leader", 30, 35, 0],
    ["Lena", "Shift Leader", 25, None, 0],
    ["Samira", "Sales Associate", 30, None, 6],
    ["Tim", "Sales Associate", 25, 25, 0],
    ["Nina", "Sales Associate", 20, 20, 2],
    ["David", "Sales Associate", 20, 20, 0],
    ["Sofia", "Sales Associate", 15, None, 0],
    ["Elias", "Cashier", 20, 20, 0],
    ["Mila", "Cashier", 15, None, 0],
    ["Luca", "Cashier", 12, 15, 0],
    ["Robin", "mini job", 10, None, 3],
    ["Emma", "mini job", 10, None, 0],
    ["Noah", "mini job", 8, None, 0],
    ["Hannah", "mini job", 6, None, 0],
]

df=pd.DataFrame(employees,columns=["Name","Role","Contract_Hours","Max_Hours","Days_Off"])
df.to_excel("example_inputs.xlsx", index=False)
print(f"Created example_inputs.xlsx with {len(df)} employees")