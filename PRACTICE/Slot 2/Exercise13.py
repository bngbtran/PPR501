# Bài tập 13:
# Cho một ma trận như sau:
# x1 = np.arange(9.0).reshape((3, 3))
# Tìm indexes của các phần tử có giá trị lớn hơn 3 và in ra
# Lưu ý: dùng hàm có sẵn của python

import numpy as np

x1 = np.arange(9.0).reshape((3, 3))
print("Matrix x1:")
print(x1)

indexes = np.where(x1 > 3)

print("\nIndexes of elements > 3:")
print(indexes)