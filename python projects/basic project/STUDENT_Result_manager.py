student = {}

while True:
    print("\n---- STUDENT RESULT MANAGEMENT SYSTEM ----")
    print("1. Add Student")
    print("2. View Student")
    print("3. check result")
    print("4. Exit")

    choice = input("enter your choice: ")

    # Add Student
    if choice == "1":
        name = input("Enter student name: ")
        roll_number = input("Enter student roll number: ")
        marks = int(input("enter student marks: "))
        student[name] = marks
        print(f"{name} Succesfully Added!") 

    elif choice == "2":
        if not student:
            print("Not student found")
        else:
            for name, marks in student.items():
                print(name, ":", marks)

    #check result
    elif choice == "3":
        name = input("Enter student name:")

        if name in student:
            marks = student[name]

            if marks >= 40:
                print(f"marks:",marks ,"/100 : PASS")
            else:
                print(f"marks:" ,marks,"/100 : FAIL")

        else:
            print("Student not found!")

    elif choice == "4":
        print("Exiting...")
        break

    else:
        print("Invalid choice! Please try again.")