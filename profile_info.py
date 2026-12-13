"""Your Day 2 student information system, now with input checking."""


def ask_number(prompt, kind):
    while True:
        try:
            return kind(input(prompt))
        except ValueError:
            print("Please enter a number.")


def student_profile():
    info = {
        "Name": input("Enter your name: "),
        "Age": ask_number("Enter your age: ", int),
        "University": input("Enter your university name: "),
        "Department": input("Enter your department: "),
        "Marks": ask_number("Enter your marks: ", float),
        "Is Student": True,
    }
    print("\n===== STUDENT INFORMATION =====")
    for key, value in info.items():
        print(f"{key}: {value}  ({type(value).__name__})")
    return info["Name"]
