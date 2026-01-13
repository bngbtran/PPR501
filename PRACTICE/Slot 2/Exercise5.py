# Bài tập 5:
# Viết một hàm đảo ngược string đã nhập vào.

def reverse_string(text):
    return text[::-1]

print("Input a string:")
string = str(input())

print(f"Reverse of '{string}' is: {reverse_string(string)}")