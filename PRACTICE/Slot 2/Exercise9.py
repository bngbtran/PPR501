# Bài tập 9:
# Input: ['a', 'b'] and n =5
# Output : ['a1', 'b1', 'a2', 'b2', 'a3', 'b3', 'a4', 'b4', 'a5', 'b5']

texts = ['a', 'b']
n = 5

for i in range (1, n):
    for text in texts:
        print(text + str(i))