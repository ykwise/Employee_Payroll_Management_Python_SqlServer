import sqlite3

class ValidationError(Exception):
    pass

def create_tables():
    conn = sqlite3.connect("payroll.db")
    cursor = conn.cursor()

    #working_days table
    cursor.execute('''
        Create table If Not Exists working_days(            
            day_name Text Unique Not Null Check(day_name in ("MONDAY","TUESDAY",'WEDNESDAY','THURSDAY','FRIDAY')),
            day_order int Primary Key 
            
        )
''')

    conn.commit()
    print("working table created")


    #pay_rates Table
    cursor.execute(''' 
    Create Table If Not Exists pay_rates(
    category Text Primary Key Not Null check(category in ('JUNIOR','SENIOR','INTERN')),
    regular_rate Decimal Not Null,
    overtime_allowed int Check(overtime_allowed in (0,1)) 

    )
''')

    conn.commit()
    print("pay rates table created")

    #employees table
    cursor.execute(''' 
        Create Table If Not Exists employees(
        emp_id int Primary Key Not null,
        name Text Not Null,
        category Text Not Null,
        Foreign Key(category) references pay_rates(category)

    
        )
    ''')

    conn.commit()
    print("Employees Table Created")

    #timesheets table
    cursor.execute(''' 
            Create Table If Not Exists timesheets(
            emp_id int  Not null,
            day_name Text Not Null,
            in_hour int Not Null check(in_hour>=0 and in_hour<=23),
            in_minute int Not Null Check(in_minute>=0 and in_minute<=59),
            out_hour int int Not Null check(out_hour>=0 and out_hour<=23),
            out_minute int Not Null Check(out_minute>=0 and out_minute<=59),
            break_minutes int Not Null,
            worked_minutes int Not Null,
            regular_minutes int Not Null,
            overtime_minutes int Not Null,
            status Text check(status in
            ("Present","ShortDay","Absent")) Not Null,
            is_late int Default 0 Check(is_late in(0,1)),
            day_pay decimal not null,
            Primary Key(emp_id,day_name),
            Foreign Key(emp_id) references employees(emp_id),
            Foreign Key(day_name) references working_days(day_name)    
        
            )
        ''')
    conn.commit()
    print("Timesheets Table Created")

    
    
    conn.close()

#For testing - showing data
def show_data(tablename):
    conn = sqlite3.connect("payroll.db")
    cursor = conn.cursor()
    
    select_query = f"select * from {tablename}"
    cursor.execute(select_query)
    data = cursor.fetchall()
    print(f"Table: {tablename}")
    for row in data:
        print(row)
    print()
   
    conn.close()

#For testing-deleting data
def delete_data(tablename):
    conn = sqlite3.connect("payroll.db")
    cursor = conn.cursor()
        
    delete_query = f"Delete  from {tablename}"
    cursor.execute(delete_query)
    conn.commit()
    print("Data Deleted SuccesFully")
        
    conn.close()


#Inserting Data into pay_rates_table
def insert_data_payrates(category,reg_rate,otallowed):
    conn = sqlite3.connect("payroll.db")
    cursor = conn.cursor()

    query = "Insert into pay_rates(category,regular_rate,overtime_allowed) values(?,?,?)"

    cursor.execute(query,(category,reg_rate,otallowed))
    conn.commit()
    conn.close()
    print("Data inserted into pay_rates table..")

#Inserting data into working_days
def insert_data_workingdays():
    conn = sqlite3.connect("payroll.db")
    cursor = conn.cursor()
    days = ["MONDAY","TUESDAY","WEDNESDAY","THURSDAY","FRIDAY"]
    day_order = 1

    query = "Insert into working_days(day_name,day_order) Values(?,?)"
    # cursor.execute(query,("Monday",day_order))
    # conn.commit()
    # print("Data Inserted into working_days")
    # day_order += 1

    for day in days:
        cursor.execute(query,(day,day_order))
        conn.commit()
        print("Data Inserted into working_days")
        day_order+=1

    show_data("working_days")
    print()


def get_time(hour,minute):
    return hour*60 + minute


#storing employees
def store_employees():
    conn = sqlite3.connect('payroll.db')
    cursor = conn.cursor()

    while True:
        try:
            n = int(input("Enter no.of Employees: "))

            if n<2:
                print("At least Two employees required ")
                continue
            break
        except ValueError:
            print("Please Enter a Valid Integer")

    for i in range(n):
        # print(f"Enter Employee {i+1} details: ")
        

        while True:
            print(f"Enter Employee {i+1} details: ")
            try:
                emp_id = int(input("Enter Employee Id:  "))

                emp_name = input("Enter Employee Name: ").strip().upper()

                if emp_name == "":
                    print("Employee Name Cannot be Empty")
                    continue

                emp_category = input("Enter Employee Category(Junior/Senior/Intern): ").strip().upper()

                if(emp_category not in ["JUNIOR","SENIOR","INTERN"]):
                    print("Employee Category Must be in (Junior,Senior,Intern)")
                    continue

                query = "Insert Into employees(emp_id,name,category)  Values(?,?,?)"
                cursor.execute(query,(emp_id,emp_name,emp_category))
                conn.commit()
                print(f"Employee Details Inserted...")
                break

            except ValueError:
                print("Please Enter Valid input")

            except sqlite3.IntegrityError:
                print(f"Employee Id {emp_id} already exists in employees table")
    print()

    print("Employees Table Data:")

    show_data("employees")
    conn.close()

#Timesheets
def store_time_sheets():
    conn = sqlite3.connect("payroll.db")
    cursor = conn.cursor()
    i=1

    while True:
        print(f"Time Sheet Entry {i}")
        try:
            emp_id = int(input("Enter Employee Id: "))

            cursor.execute('select * from employees where emp_id=?',(emp_id,))
            employee = cursor.fetchone()

            if not employee:
                print(f"Employee with Id {emp_id} is not registered")
                return

            
            day_name = input("Enter Day(Monday-Friday): ").strip().upper()

            cursor.execute('select * from working_days where day_name = ?',(day_name,))

            day = cursor.fetchone()

            if not day:
                print("Please Enter Valid Day from (Monday - Friday)")
                continue
            # break

            #---------------
            # while day is  None:
            #     print("Please Enter Valid Day from (Monday - Friday)")
            #     day_name = input("Enter Day(Monday-Friday): ").strip().upper()
            #     cursor.execute('select * from working_days where day_name = ?',(day_name,))
            #     day = cursor.fetchone()
            #--------------------
            cursor.execute("Select * from timesheets where emp_id = ? and day_name = ?",(emp_id,day_name))

            timesheets_record = cursor.fetchone()

            if timesheets_record is not None:
                print(f"Time Sheet Entry for Employee_id : {emp_id} and Day: {day_name} is already exists...")
                return
            
            #Validating In Time
            in_hour = int(input("Enter In Hour(0-23): "))
            while in_hour<0 or in_hour>23:
                print("In Hour should be between 0 and 23")
                in_hour = int(input("Enter In Hour(0-23): "))

            in_minute = int(input("Enter In minutes(0-59): "))
            while in_minute<0 or in_minute>59:
                print("In minutes should be between 0 and 59")
                in_minute = int(input("Enter In Time(0-59): "))

            in_time = get_time(in_hour,in_minute)
            print(f"In Time: {in_time} minutes")

            #Validating out time
            out_hour = int(input("Enter Out Hour(0-23): "))
            while out_hour<0 or out_hour>23:
                print("Out Hour should be between 0 and 23")
                out_hour = int(input("Enter Out Hour(0-23): "))

            out_minute = int(input("Enter Out minute(0-59): "))
            while out_minute<0 or out_minute>59:
                print("Out minute should be between 0 and 59")
                out_minute = int(input("Enter out minutes(0-59): "))

            out_time = get_time(out_hour,out_minute)
            

            while(out_time < in_time):
                print("Out Time should be greater than In time")
                out_hour = int(input("Enter Out Hour(0-23): "))
                while out_hour<0 or out_hour>23:
                                print("Out Hour should be between 0 and 23")
                                out_hour = int(input("Enter Out Hour(0-23): "))
                out_minute = int(input("Enter Out minute(0-59): "))
                while out_minute<0 or out_minute>59:
                                print("Out minute should be between 0 and 59")
                                out_minute = int(input("Enter out minutes(0-59): "))
                out_time = get_time(out_hour,out_minute)
            print(f"Out Time: {out_time} minutes")

            #------------------------------------

            break_time = int(input("Enter Break Duration in Minutes: "))
            print(f"Break Duration: {break_time} minutes")

            worked_time = (out_time-in_time)-break_time
            regular_time = 480
            is_late = 0
            overtime_minutes = 0
            if(worked_time > 480):
                 overtime_minutes = worked_time - regular_time
            else:
                 overtime_minutes = 0

            day_pay = 0

            #Attendance Status 
            if(worked_time >= regular_time):
                status = "Present"
                
            elif(worked_time>=240 and worked_time < regular_time ):
                status = "ShortDay"
                regular_time = worked_time
                
            else:
                 status = "Absent"

            #late calculations

            if in_time > 555:
                 is_late = 1
            else:
                 is_late = 0

            #Getting Employees Category and Regular Rate
            cursor.execute("select p.regular_rate,p.overtime_allowed from pay_rates p join employees e on p.category = e.category where e.emp_id = ?",(emp_id,))

            data = cursor.fetchone()
            
            regular_rate = data[0]
            overtime_allowed = data[1]
            overtime_amount = 0

            print(f"Regular Rate for Employee with Id: {emp_id}: {regular_rate}")

            if(overtime_allowed == 1):
                print(f"Is Overtime Allowed: Yes")
                overtime_amount = 1.5 * regular_rate

            else:
                print(f"Is Ovetime Allowed:No")
            print(f"overtime amount : {overtime_amount}")

            
            # day pay amount Amount
            if(worked_time >480):
                #day_pay = (regular_time/60) * regular_rate + (3*overtime_amount)
                if(overtime_minutes >=180):
                     day_pay = (regular_time/60) * regular_rate + (3*overtime_amount)
                if(overtime_minutes > 0 and overtime_minutes<180):
                     day_pay = (regular_time/60) * regular_rate + (overtime_minutes/60)*overtime_amount
                
            elif(worked_time>=240 and worked_time <= regular_time):
                day_pay = (worked_time/60) * regular_rate
            else:
                 day_pay= 0
                
            print(f"Day Pay : {day_pay}") 

            query = "insert into timesheets(emp_id,day_name,in_hour,in_minute,out_hour,out_minute,break_minutes,worked_minutes,regular_minutes,overtime_minutes,status,is_late,day_pay) values(?,?,?,?,?,?,?,?,?,?,?,?,?)"

            cursor.execute(query,(emp_id,day_name,in_hour,in_minute,out_hour,out_minute,break_time,worked_time,regular_time,overtime_minutes,status,is_late,day_pay))
            conn.commit()
            print(f"Timesheet for emp_id {emp_id} and dayname : {day_name} is inserted...")
            print()

            i+=1

            choice = input("Enter Do you want to continue(Y/N): ").strip().upper()

            while choice == "" or choice not in["Y","N"]:
                 print("Please Enter Yes(Y) or NO(N)")
                 choice = input("Enter Do you want to continue(Y/N): ").strip().upper()

            if choice == "N":
                 break
                                         
        except ValueError:
            print("Please Enter Valid Input.")

#Missing timesheets
def see_missing_timesheets():
    conn = sqlite3.connect("payroll.db")
    cursor = conn.cursor()

    cursor.execute("select e.emp_id, w.day_name from employees e cross join working_days w left join timesheets t on t.emp_id = e.emp_id and t.day_name = w.day_name where t.emp_id is null order by w.day_order ")

    data = cursor.fetchall()

    if not data:
         print("All Time Sheets were recorded")
         return
    else:

        print("Time Sheets to be filled")
        for row in data:
            print(row)

    return len(data) == 0

#generating payroll
def payroll_summary():
    conn = sqlite3.connect("payroll.db")
    cursor = conn.cursor()

    if  see_missing_timesheets() == False:
         print("There are timesheets to be filled..")
         
    cursor.execute("select emp_id, sum(day_pay),sum(Case When is_late = 1 Then 1 Else 0 End) from timesheets group by emp_id")
    data = cursor.fetchall()
    res ={}
    # emp_id = data[0][0]
    # gross = data[0][1]
    # late_marks = data[0][2]
    for i in range(len(data)):
         emp_id = data[i][0]
         gross = data[i][1]
         late_marks = data[i][2]
         cursor.execute("select p.regular_rate,e.category,e.name from employees e join pay_rates p on e.category = p.category where e.emp_id = ?",(emp_id,))
         details = cursor.fetchone()
        #  category = details[0]
         reg_rate = details[0]
         category = details[1]
         emp_name = details[2]

         for row in data:
              res[emp_id] = {
                   "Name" : emp_name,
                   "category" : category,
                   "Regular Rate" : reg_rate,
                   "present" : 0,
                   "shortdays" : 0,
                   "absent" : 0,                  
                   "late_marks" : late_marks,
                   "regular hours" : 0,
                   "overtime hours" : 0,
                   "Gross Pay" : gross,
                   "Deduction" : 0,
                   "NetPay" : 0
              }    
    
    for emp_id in res:
        cursor.execute('''select sum(Case When status = "Present" Then 1 Else 0 End),sum(Case When status = "ShortDay" Then 1 Else 0 End),sum(Case When status = "Absent" Then 1 Else 0 End), sum(regular_minutes),sum(overtime_minutes) from timesheets group by emp_id having emp_id = ?''',(emp_id,))

        data = cursor.fetchone()
        present = data[0]
        shortday = data[1]
        absent = data[2]
        regularhours = f"{str(data[3]//60)}h {str(data[3]%60)}min"
        overtimehrs = f"{str(data[4]//60)}h {str(data[4]%60)}min"

        r = res[emp_id]
        r["present"] = present
        r["shortdays"] = shortday
        r["absent"] = absent
        r["regular hours"] = regularhours
        r["overtime hours"] = overtimehrs
        deduction = 0
        netpay = 0

        if(r["late_marks"] >=3 ):
            deduction = 2*r["Regular Rate"]
            netpay = r["Gross Pay"]-deduction
            r["NetPay"] = netpay
            r["Deduction"]+=deduction
        else:
             
             r["Deduction"] = deduction
             netpay = r["Gross Pay"] - deduction
             r["NetPay"] = netpay

    #print(res)
    print()

    #Doing bubble sort
    employees = []
    for id in res:
         employees.append(id)
    n = len(employees)

    for i in range(n-1):
         swap = False

         for j in range(n-1-i):
              a = employees[j]
              b = employees[j+1]

              if(res[a]["NetPay"]<res[b]["NetPay"] or(res[a]["NetPay"]==res[b]["NetPay"] and res[a]["late_marks"] > res[b]["late_marks"])):
                   employees[j],employees[j+1] = employees[j+1],employees[j]
                   swap = True

         if not swap:
              break
                        
    print(f"sorted Employees: {employees}")
    print()
    

    rank = 1
    print(f"Rank  EmployeeId  Name  Category  Present  Short_Days  Absent  LAte_Marks  Regular_Hours  OverTime_Hours  Gross_Pay  Deduction  Net_Pay")

    for id in employees:
         r=res[id]
         print(f"{rank:<7}{id:<11}{r["Name"]:<7}{r["category"]:<13}{r["present"]:<8}{r["shortdays"]:<12}{r["absent"]:<8}{r["late_marks"]:<11}{r["regular hours"]:<14}{r["overtime hours"]:<16}{r["Gross Pay"]:<12}{r["Deduction"]:<10}{r["NetPay"]:<8}")
         rank+=1

#category wise report
def category_report():
     conn = sqlite3.connect("payroll.db")
     cursor = conn.cursor()    

     cursor.execute("select e.category,count(Distinct e.emp_id),sum(t.regular_minutes/60)+" " sum(t.regular_minutes%60),sum(t.overtime_minutes/60)+" " sum(t.overtime_minutes%60),sum(t.day_pay),Avg(t.day_pay) from employees e  left join timesheets t on e.emp_id = t.emp_id group by e.category")

     data = cursor.fetchall()
     print("-----Category Report-----")
     print(f"{"Categoty":<8} {"Employees":<8} {"Total_Regular_Hours":<8}    {"Total_overtime_Hours":<8} {"Total_Net_Pay":<8} {"Average_Net_Pay":<8}")
     for row in data:
          category = row[0]
          employees = row[1]
          total_reg_hrs = row[2]
          total_ot_hrs = row[3]
          total_net_pay = row[4]
          avg_net_pay = row[5]

          print(f"{category:<14}{employees:<11}{total_reg_hrs:<24}{total_ot_hrs:<18}{total_net_pay:<15}{avg_net_pay:<8}")
        
     conn.close()

 #Application Entry Point        
def run_program():
   
    create_tables()
    print()
    
    while True:
         print("-----Menu-----")
         print("\n1.Register Employees\n2.Enter Timesheet\n3.Check Missing Sheeets\n4.Generate Payroll summary\n5.Category Wise Report\n6.Exit")
         try:
              choice = int(input("Enter the choice: "))

              if choice == 1:
                   store_employees()
              elif choice == 2:
                    store_time_sheets()
              elif choice == 3:
                   see_missing_timesheets()
              elif choice == 4:
                   payroll_summary()
              elif choice == 5:
                   category_report()
              elif choice == 6:
                   print("Exiting...")
                   break
              else:
                   print("Please Enter a Number from (1-6)") 
                   continue                    
         except ValueError:
              print("Please Enter Valid Input")

    show_data("pay_rates")

    
    
run_program()
    


