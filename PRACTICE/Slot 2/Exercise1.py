# Bài tập 1: Viết một vòng lặp while bắt đầu từ ký tự cuối cùng trong chuỗi và hoạt động ngược lại ký tự đầu tiên trong chuỗi, in mỗi ký tự trên một dòng riêng biệt, trừ lùi.

print("Input your string:")
texts = input()

i = len(texts) - 1

while i >= 0:
    print(texts[i])
    i -= 1