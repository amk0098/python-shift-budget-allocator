import os
from allocator import load_employees, allocate_hours
from export import COLUMNS, save_to_excel

# Find the Excel file next to this script
script_dir = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(script_dir, "inputs.xlsx")

try:
    df = load_employees(file_path)
    print("Data loaded successfully!")
except FileNotFoundError:
    print(f"Error: Could not find the file at {file_path}")
    exit()


try:
    total_store_hours = float(
        input("Enter the total available hours for the store this week: ")
    )
except ValueError:
    print("Error: Please enter a valid number.")
    exit()

print(f"\nTotal Weekly Budget: {total_store_hours} hours")
print("--------------------------------------------------")

try:
    result = allocate_hours(df, total_store_hours)
except ValueError as error:
    print(f"WARNING: {error}")
    exit()

output_path = os.path.join(script_dir, "allocation.xlsx")
save_to_excel(result, output_path)

print("\nSuggested allocation:")
print(result[COLUMNS].to_string(index=False))

total_allocated = result["Allocated_Hours"].sum()
print(f"\nTotal allocated: {total_allocated} of {total_store_hours} hrs")

off_all_week = result[result["Days_Off"] >= 6]
if len(off_all_week) > 0:
    print(f"Off all week: {', '.join(off_all_week['Name'])}")
at_limit = result[result["At_Limit"]]
if len(at_limit) > 0:
    print(f"Reached their maximum hours: {', '.join(at_limit['Name'])}")

unused = total_store_hours - total_allocated
if unused > 0:
    print(f"Not allocated: {unused:.2f} hrs")

print(f"\nAllocation saved to: {output_path}")