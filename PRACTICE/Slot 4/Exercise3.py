# # Exercise 3: Tạo một Class Employee, với 3 thuộc tính là ID, name và salary
# Salary là một private property và 
# Tạo một method để set giá trị cho salary
# Tạo một method để hiển thị salary

class Employee:
    def __init__(self, emp_id, name):
        self.id = emp_id
        self.name = name
        self.__salary = 0 

    def set_salary(self, salary):
        if salary >= 0:
            self.__salary = salary
        else:
            print("Invalid salary !!!")

    def show_salary(self):
        print(f"Salary of {self.name}: {self.__salary}")

employee1 = Employee(101, "Bao Tran")

employee1.set_salary(1500)
employee1.show_salary()
