import sqlite3

# ----------------- DATABASE CONNECTION -----------------
con = sqlite3.connect("GradingSystem.db")
con.execute("PRAGMA foreign_keys = ON;")
c = con.cursor()

# ----------------- TABLE CREATION -----------------

# Admin table
c.execute("""
CREATE TABLE IF NOT EXISTS Admin(
    admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

# Student table
c.execute("""
CREATE TABLE IF NOT EXISTS StudentUsers(
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    batch TEXT,
    roll_no INTEGER UNIQUE,
    year INTEGER
)
""")

# Marks table
c.execute("""
CREATE TABLE IF NOT EXISTS Marks(
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    user_id INTEGER UNIQUE,
    s1 INTEGER, s2 INTEGER, s3 INTEGER, s4 INTEGER, s5 INTEGER,
    total INTEGER,
    grade TEXT,
    FOREIGN KEY (user_id) REFERENCES StudentUsers(user_id) ON DELETE CASCADE
)
""")

con.commit()

# ----------------- GRADE CALCULATION -----------------

def calculate_grade(total):
    avg = total / 5
    if avg >= 90:
        return "A"
    elif avg >= 80:
        return "B"
    elif avg >= 70:
        return "C"
    elif avg >= 60:
        return "D"
    else:
        return "FAIL"


def get_marks(subject):
    while True:
        try:
            m = int(input(f"Enter {subject} Marks (0-100): "))
            if 0 <= m <= 100:
                return m
            else:
                print("Marks must be between 0 and 100")
        except ValueError:
            print("Enter valid number")

# ----------------- REGISTRATION -----------------

def admin_register():
    print("\n<==========> ADMIN REGISTER <==========>\n")
    username = input("Enter Username: ")
    password = input("Enter Password: ")
    try:
        c.execute("INSERT INTO Admin VALUES(NULL,?,?)", (username, password))
        con.commit()
        print("Admin Registered Successfully")
    except sqlite3.IntegrityError:
        print("Username already exists")


def student_register():
    print("\n<==========> STUDENT REGISTER <==========>\n")
    username = input("Enter Username: ")
    password = input("Enter Password: ")
    batch = input("Enter Batch: ")

    try:
        roll_no = int(input("Enter Roll No: "))
        year = int(input("Enter Year: "))

        c.execute(
            "INSERT INTO StudentUsers VALUES(NULL,?,?,?,?,?)",
            (username, password, batch, roll_no, year)
        )
        con.commit()
        print("Student Registered Successfully")
    except ValueError:
        print("Roll No and Year must be numeric")
    except sqlite3.IntegrityError:
        print("Username or Roll No already exists")

# ----------------- LOGIN -----------------

def login():
    print("\n<==========> LOGIN <==========>\n")
    username = input("Username: ")
    password = input("Password: ")

    admin = c.execute(
        "SELECT * FROM Admin WHERE username=? AND password=?",
        (username, password)
    ).fetchone()

    student = c.execute(
        "SELECT * FROM StudentUsers WHERE username=? AND password=?",
        (username, password)
    ).fetchone()

    if admin:
        print("Admin Login Successful")
        admin_menu()
    elif student:
        print("Student Login Successful")
        student_menu(student[0])
    else:
        print("Invalid Login")

# ----------------- ADMIN MENU -----------------

def admin_menu():
    while True:
        print("\n<==========> ADMIN MENU <==========>\n")
        print("1.Add Student")
        print("2.Update Student")
        print("3.Delete Student ")
        print("4.View All Students")
        print("5.Logout")

        ch = input("Enter choice(1-5): ")

        if ch == "1":
            add_student()
        elif ch == "2":
            update_student()
        elif ch == "3":
            delete_student()
        elif ch == "4":
            view_all_students()
        elif ch == "5":
            break
        else:
            print("Invalid choice")

# ----------------- ADD MARKS -----------------

def add_student():
    print("\n <==========> ADD STUDENT MARKS <==========>\n")
    username = input("Enter Student Username: ")

    student = c.execute(
        "SELECT user_id, username FROM StudentUsers WHERE username=?",
        (username,)
    ).fetchone()

    if not student:
        print("Student not found")
        return

    user_id, name = student

    s1 = get_marks("Subject 1")
    s2 = get_marks("Subject 2")
    s3 = get_marks("Subject 3")
    s4 = get_marks("Subject 4")
    s5 = get_marks("Subject 5")

    total = s1 + s2 + s3 + s4 + s5
    grade = calculate_grade(total)

    try:
        c.execute(
            "INSERT INTO Marks VALUES(NULL,?,?,?,?,?,?,?,?,?)",
            (name, user_id, s1, s2, s3, s4, s5, total, grade)
        )
        con.commit()
        print("Marks Added Successfully")
    except sqlite3.IntegrityError:
        print("Marks already exist")

# ----------------- UPDATE MARKS -----------------

def update_student():
    try:
        print("\n<==========> UPDATE STUDENT MARKS <==========>\n")
        roll_no = int(input("Enter Roll No: "))
    except ValueError:
        print("Invalid Roll No")
        return

    student = c.execute(
        "SELECT user_id, username FROM StudentUsers WHERE roll_no=?",
        (roll_no,)
    ).fetchone()

    if not student:
        print("Student not found")
        return

    user_id, name = student

    s1 = get_marks("Subject 1")
    s5 = get_marks("Subject 5")

    old = c.execute(
        "SELECT s2, s3, s4 FROM Marks WHERE user_id=?",
        (user_id,)
    ).fetchone()

    if not old:
        print("Marks not found")
        return

    s2, s3, s4 = old
    total = s1 + s2 + s3 + s4 + s5
    grade = calculate_grade(total)

    c.execute(
        "UPDATE Marks SET s1=?, s5=?, total=?, grade=? WHERE user_id=?",
        (s1, s5, total, grade, user_id)
    )
    con.commit()
    print("Marks Updated Successfully")

# ----------------- DELETE MARKS -----------------

def delete_student():
    try:
        print("\n<=========> DELETE STUDENT MARKS <==========>\n")
        roll_no = int(input("Enter Roll No: "))
    except ValueError:
        print("Invalid Roll No")
        return

    student = c.execute(
        "SELECT user_id FROM StudentUsers WHERE roll_no=?",
        (roll_no,)
    ).fetchone()

    if not student:
        print("Student not found")
        return

    c.execute("DELETE FROM Marks WHERE user_id=?", (student[0],))
    con.commit()
    print("Marks Deleted Successfully")

# ----------------- VIEW ALL -----------------
def view_all_students():
    print("\n<=========> VIEW ALL STUDENTS <==========>\n")
    rows = c.execute("""
        SELECT m.name, s.batch, s.roll_no, s.year, m.total, m.grade
        FROM StudentUsers s
        JOIN Marks m ON s.user_id = m.user_id
        ORDER BY s.roll_no
    """).fetchall()

    # Heading
    print("\n{:<20}{:<15}{:<15}{:<15}{:<15}{:<15}".format(
        "NAME", "BATCH", "ROLL NO", "YEAR", "TOTAL", "GRADE"
    ))
    print("-" * 75)

    # Data rows
    for r in rows:
        print("{:<20}{:<15}{:<15}{:<15}{:<15}{:<15}".format(
            r[0], r[1], r[2], r[3], r[4], r[5]
        ))



# ----------------- STUDENT MENU -----------------

def student_menu(user_id):
    while True:
        print("\n<==========> STUDENT MENU <==========>\n")
        print("1.View My Marks")
        print("2.View My Profile")
        print("3.Change Password")
        print("4.Logout")

        ch = input("Enter choice(1-4): ")

        if ch == "1":
            view_my_marks(user_id)
        elif ch == "2":
            view_my_profile(user_id)
        elif ch == "3":
            change_student_password(user_id)
        elif ch == "4":
            break
        else:
            print("Invalid choice")

# ----------------- STUDENT FUNCTIONS -----------------

def view_my_marks(user_id):
    row = c.execute(
        "SELECT name,s1,s2,s3,s4,s5,total,grade FROM Marks WHERE user_id=?",
        (user_id,)
    ).fetchone()

    if row:
        print("\n<==========> VIEW MY MARKS <==========>\n")
        print("\nName:", row[0])
        print("Marks:", row[1:6])
        print("Total:", row[6])
        print("Grade:", row[7])
    else:
        print("Marks not found")


def view_my_profile(user_id):
    row = c.execute(
        "SELECT username,batch,roll_no,year FROM StudentUsers WHERE user_id=?",
        (user_id,)
    ).fetchone()

    if row:
        print("\n<==========> VIEW MY PROFILE <==========>\n")
        print("\nUsername:", row[0])
        print("Batch:", row[1])
        print("Roll No:", row[2])
        print("Year:", row[3])


def change_student_password(user_id):
    print("\n<==========> CHANGE PASSWORD <==========>\n")
    input("Enter Name:")
    old = input("Enter Old Password: ")

    pwd = c.execute(
        "SELECT password FROM StudentUsers WHERE user_id=?",
        (user_id,)
    ).fetchone()

    if pwd[0] != old:
        print("Wrong Password")
        return

    new = input("Enter New Password: ")
    confirm = input("Confirm Password: ")

    if new != confirm:
        print("Password mismatch")
        return

    c.execute(
        "UPDATE StudentUsers SET password=? WHERE user_id=?",
        (new, user_id)
    )
    con.commit()
    print("Password Changed Successfully")

# ----------------- MAIN MENU -----------------

while True:
    print("\n<==========> STUDENT GRADING SYSTEM <==========>\n")
    print("\nWELCOME TO STUDENT GRADING SYSTEM\n")
    print("1.Admin Register")
    print("2.Student Register")
    print("3.Login")
    print("4.Exit")

    ch = input("Enter choice(1-4): ")

    if ch == "1":
        admin_register()
    elif ch == "2":
        student_register()
    elif ch == "3":
        login()
    elif ch == "4":
        print("\nTHANK YOU FOR USING STUDENT GRADING SYSTEM\n")
        break
    else:
        print("Invalid choice")

con.close()
