# Exercise 2: Tạo một class Student, có 4 thuộc tính là school_name, strudent_list, id và name.
# Viết một class với các yêu cầu sau:
# Tự suy nghĩ biến nào nên là class variable hay instance variable
# Tạo 2 sinh viên với thông tin của em và bạn em
# student_list là một list chứa các sinh viên học cùng một trường
# Khi một đối tượng mới được tạo ra thì tự động thêm vào student_list.
# In thông tin của các đối tượng và student_list

class Student:
    school_name = "University of Technology"
    student_list = []

    def __init__(self, student_id, name):
        self.id = student_id
        self.name = name

        Student.student_list.append(self)

    def show_info(self):
        print(f"ID: {self.id}, Name: {self.name}, School: {Student.school_name}")

student1 = Student(1, "Bao Tran")
student2 = Student(2, "Khai Trieu")

student1.show_info()
student2.show_info()