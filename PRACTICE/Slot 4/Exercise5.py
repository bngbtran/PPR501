# # Exercise 5: Tạo class Person có: 2 thuộc tính (tên, tuổi), và 1 method là show thông tin
# Tạo class Student có: 2 thuộc tính như trên, và thêm 1 mssv, và 1 method là show thông tin
# Tạo một class ExStudent thừa kế từ student thêm thuộc tính thời gian tốt nghiệp, 2 method là set thời gian tốt nghiệp và show tất cả thông tin của ExStudent

class Person:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def show_info(self):
        print(f"Name: {self.name}, Age: {self.age}")

class Student(Person):
    def __init__(self, name, age, mssv):
        super().__init__(name, age) 
        self.mssv = mssv

    def show_info(self):
        print(f"Name: {self.name}, Age: {self.age}, MSSV: {self.mssv}")

class ExStudent(Student):
    def __init__(self, name, age, mssv):
        super().__init__(name, age, mssv)
        self.graduation_time = None

    def set_graduation_time(self, graduation_time):
        self.graduation_time = graduation_time

    def show_all_info(self):
        print(
            f"Name: {self.name}, "
            f"Age: {self.age}, "
            f"MSSV: {self.mssv}, "
            f"Graduation Time: {self.graduation_time}"
        )

person = Person("Bao Tran", 30)
person.show_info()

student = Student("Khai Trieu", 20, "SV001")
student.show_info()

ex_student = ExStudent("ABC", 23, "SV100")
ex_student.set_graduation_time("06/2025")
ex_student.show_all_info()
