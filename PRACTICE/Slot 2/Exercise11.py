# Bài tập 11:
# Tạo một ma trận ngẫu nhiên với shape là (5,1,4)
# Tạo một ma trận khác với giá trị tăng dần từ trái qua phải và từ trên xuống dưới với shape là (3, 4)
# Sau đó cộng 2 ma trận lại với nhau để có được một ma trận mới

import numpy as np

matrix_random = np.random.rand(5, 1, 4)
print("Random matrix (5,1,4):")
print(matrix_random)

matrix_inc = np.arange(1, 13).reshape(3, 4)
print("\nIncreasing matrix (3,4):")
print(matrix_inc)