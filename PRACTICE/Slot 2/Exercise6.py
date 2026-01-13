# Bài tập 6:
# Viết lại một chương trình tính giá trị trung bình của một danh sách các số được người dùng nhập vào.
# Chương trình:
# ● In ra danh sách các phần tử của list
# ● In ra giá trị trung bình
# ● Nhập done thì dừng nhập liệu

numbers = []

while True:
    value = input("Input a number (or type 'done' to finish): ")

    if value == "done":
        break

    try:
        number = float(value)
        numbers.append(number)
    except ValueError:
        print("Invallid !!!")

print("List of numbers:", numbers)

if len(numbers) > 0:
    average = sum(numbers) / len(numbers)
    print("Average value:", average)
else:
    print("Not Found !!!")