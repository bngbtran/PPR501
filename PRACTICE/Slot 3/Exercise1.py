# Exercise 1: Nếu số chẵn thì bình phương, số lẻ thì nhân đôi

def binh_phuong(x):
    return x * x

def nhan_doi(x):
    return x * 2

def main():
    a = int(input("Input a: "))

    if a % 2 == 0:
        print("Result: %d" %binh_phuong(a))
    else:
        print("Result: %d" %nhan_doi(a))

main()
