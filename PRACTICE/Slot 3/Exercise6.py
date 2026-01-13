# Exercise 6: Cho dãy số sau numbers = [1, 2, 3, 4]
# Hãy dùng map và lambda tạo ra một list mới với logic như sau:
# Chẵn thì bình phương, lẻ thì nhân đôi

numbers = [1, 2, 3, 4]

def binh_phuong(n):
    return n * n

def nhan_doi(n):
    return n * 2

result = list(
    map(lambda x : binh_phuong(x) if x % 2 == 0 else nhan_doi(x), numbers)
)

print(numbers)
print("Result:")
print(result)