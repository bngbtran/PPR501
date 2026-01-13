# Exercise 1: Tạo một class Vehicle, có 3 thuộc tính là brand_name, model, và color.
# Tạo một object từ class Vehicle ở trên với các parameter sau:
# ‘Toyota’, ‘Vios’, ‘red’
# ‘Kia’, ‘K3’, ‘blue’
# Và sau đó in toàn bộ thông tin của 2 objects ở trên

class Vehicle:
    def __init__(self, brand_name, model, color):
        self.brand_name = brand_name
        self.model = model
        self.color = color

    def show_info(self):
        print(f"Brand: {self.brand_name}, Model: {self.model}, Color: {self.color}")

vehicle1 = Vehicle("Toyota", "Vios", "red")
vehicle2 = Vehicle("Kia", "K3", "blue")

vehicle1.show_info()
vehicle2.show_info()
