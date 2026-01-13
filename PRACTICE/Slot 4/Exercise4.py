# # Exercise 4: Tạo một Class Person với các điều kiện sau:
# Có một thuộc tính là age (private) có giá trị mặc định là 20
# Có hàm (def) giúp show age
# Có hàm (def) giúp set age
# Thực hiện theo các bước sau:
# Tạo object david và thử truy cập thuộc tính age
# Hiển thị độ tuổi của david
# Set độ tuổi cho david là 99
# Hiển thị độ tuổi của david

class Person:
    def __init__(self):
        self.__age = 20 

    def show_age(self):
        print(f"Age: {self.__age}")

    def set_age(self, age):
        self.__age = age

david = Person()

print(david.__age)
