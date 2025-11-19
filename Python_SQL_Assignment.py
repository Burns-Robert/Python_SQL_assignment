import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

#Section 1 - Set up the database

# Section 1a - Connect to an SQLite database
conn = sqlite3.connect("company.db")
cursor = conn.cursor()

# Section 1a - Create Departments Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
)
""")

# Section 1c - Create Employees Table with Foreign Key
cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER,
    department_id INTEGER,
    salary REAL,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE
)
""")

conn.commit()
print("Database schema updated with relational tables!")

#Section 2 - Implement CRUD 

# Section 2a - Give my departments table some data
departments = [("HR",), ("IT",), ("Finance",), ("Marketing",)]
cursor.executemany("INSERT OR IGNORE INTO departments (name) VALUES (?)", departments)
conn.commit()
print("Departments inserted successfully!")

# Section 2b - Fetch department IDs
cursor.execute("SELECT id, name FROM departments")
departments_dict = {name: dept_id for dept_id, name in cursor.fetchall()}

# Section 2c - Give my employees table some data with Department References
employees = [
    ("Alice", 30, departments_dict["HR"], 50000),
    ("Bob", 25, departments_dict["IT"], 60000),
    ("Charlie", 35, departments_dict["Finance"], 70000),
    ("David", 28, departments_dict["Marketing"], 55000)
]

cursor.executemany("INSERT INTO employees (name, age, department_id, salary) VALUES (?, ?, ?, ?)", employees)
conn.commit()
print("Employees inserted successfully!")

# Functions

# Section 2d - Add new department function
def add_department():
    name = input("Enter department name: ")

    cursor.execute("INSERT INTO departments (name) VALUES(?)",
                   (name,))
    conn.commit()
    print(f"\nDepartment {name} added successfully!\n")

# view table of departments
def view_departments():
    cursor.execute("SELECT * FROM departments")
    departments = cursor.fetchall()

    if not departments:
        print("\nNo departments found.\n")
    else:
        df = pd.DataFrame(departments, columns=["ID", "Name"])
        print("\nDepartment List:")
        print(df.to_string(index=False))
        #print("\nDepartment List:")
        #for dep in departments:
        #    print(dep)
    print()

# Section 2e - Add new employee function
def add_employee():
    global departments_dict
    name = input("Enter name: ")
    age = int(input("Enter age: "))
    department = input("Enter department: ")
    salary = float(input("Enter salary: "))

    cursor.execute("INSERT INTO employees (name, age, department_id, salary) VALUES (?, ?, ?, ?)",
                   (name, age, departments_dict[department], salary))
    conn.commit()
    print(f"\nEmployee {name} added successfully!\n")

# view table of employees
def view_employees():
    cursor.execute("SELECT * FROM employees")
    employees = cursor.fetchall()

    if not employees:
        print("\nNo employees found.\n")
    else:
        df = pd.DataFrame(employees, columns=["ID", "Name", "Age", "Department_ID", "Salary"])
        print("\nEmployee List:")
        print(df.to_string(index=False))
        #print("\nEmployee List:")
        #for emp in employees:
        #    print(emp)
    print()

# Section 2f - Update an employees salary
def update_employee_salary():
    emp_id = int(input("Enter Employee ID to update salary: "))

    cursor.execute("SELECT * FROM employees WHERE id = ?", (emp_id,))
    employee = cursor.fetchone()

    if not employee:
        print("\nEmployee not found!\n")
        return

    print("\nUpdating Employee:", employee)

    salary = input("Enter new salary (or press Enter to keep the same): ")

    salary = float(salary) if salary else employee[4]

    cursor.execute("UPDATE employees SET salary = ? WHERE id = ?",
                   (salary, emp_id))
    conn.commit()
    print(f"\nEmployee ID {emp_id} updated successfully!\n")

# Section 2g - Delete an employee
def delete_employee():
    emp_id = int(input("Enter Employee ID to delete: "))

    cursor.execute("SELECT * FROM employees WHERE id = ?", (emp_id,))
    employee = cursor.fetchone()

    if not employee:
        print("\nEmployee not found!\n")
        return

    confirm = input(f"Are you sure you want to delete {employee[1]}? (yes/no): ").lower()
    if confirm == "yes":
        cursor.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
        conn.commit()
        print(f"\nEmployee ID {emp_id} deleted successfully!\n")
    else:
        print("\nDelete action canceled.\n")

# Section 2h - view table of employees and departments
def display_employee_and_departments():
    cursor.execute(
    """SELECT employees.id, employees.name, employees.age, departments.name, employees.salary
    FROM employees
    JOIN departments ON employees.department_id = departments.id
    """)

    employees_with_departments = cursor.fetchall()

    print("\nEmployee Details with Department Names:")
    for emp in employees_with_departments:
        print(emp)

# Section 3 - Perform data analysis and visualizations

# Section 3a - Count employees by department and show a table
def count_employees_by_department():
    cursor.execute("""
    SELECT employees.id, employees.name, employees.age, departments.name, employees.salary
    FROM employees
    JOIN departments ON employees.department_id = departments.id
    """)
    rows = cursor.fetchall()

    df = pd.DataFrame(rows, columns=["id", "name", "age", "department", "salary"])

    department_counts = df["department"].value_counts()

    counts_df = department_counts.reset_index()
    counts_df.columns = ["Department", "Employee Count"]

    print("\nNumber of Employees per Department:")
    print(counts_df.to_string(index=False))  # no dtype line, no index

#Section 3b - Plot a bar chart showing count of employees by department
    # Visual output
    print("Bar chart generated!")
    plt.figure(figsize=(8, 5))
    department_counts.plot(kind="bar", color="skyblue")
    plt.title("Number of Employees per Department")
    plt.xlabel("Department")
    plt.ylabel("Number of Employees")
    plt.xticks(rotation=45)
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.show()

# Bonus section 4a - Search employee by name
def search_employee_by_name():
    name = input("Enter employee name to search: ")

    # Use LIKE for partial matches, case-insensitive
    cursor.execute("""
        SELECT employees.id, employees.name, employees.age, departments.name, employees.salary
        FROM employees
        JOIN departments ON employees.department_id = departments.id
        WHERE employees.name LIKE ?
    """, (f"%{name}%",))

    results = cursor.fetchall()

    if not results:
        print(f"\nNo employees found matching '{name}'.\n")
    else:
        df = pd.DataFrame(results, columns=["ID", "Name", "Age", "Department", "Salary"])
        print("\nSearch Results:")
        print(df.to_string(index=False))
        #print("\nSearch Results:")
        #for emp in results:
        #    print(emp)
    print()

# Menu function
def menu():
    while True:
        print("\nEmployee Management System")
        print("1. Add Department")
        print("2. View Departments")        
        print("3. Add Employee")
        print("4. View Employees")
        print("5. Update Employee Salary")
        print("6. Delete Employee")
        print("7. View Employees and Departments")
        print("8. Show Employee Count by Department")
        print("9. Search Employee by Name")
        print("10. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            add_department()
        elif choice == "2":
            view_departments()
        elif choice =="3":
            add_employee()
        elif choice == "4":
            view_employees()
        elif choice == "5":
            update_employee_salary()
        elif choice == "6":
            delete_employee()
        elif choice == "7":
            display_employee_and_departments()
        elif choice == "8":
            count_employees_by_department()
        elif choice == "9":
            search_employee_by_name()
        elif choice == "10":
            print("\nExiting... Goodbye!")

            #Bonus section 4b - Export employee data to a CSV file
            cursor.execute(
            """SELECT employees.id, employees.name, employees.age, departments.name, employees.salary
            FROM employees
            JOIN departments ON employees.department_id = departments.id
            """)
            rows = cursor.fetchall()

            df = pd.DataFrame(rows, columns=["id", "name", "age", "department", "salary"])
            df.to_csv("company.csv", index=False)

            conn.close()
            break
        else:
            print("\nInvalid choice! Please enter a number between 1 and 5.\n")

# Run the menu
menu()