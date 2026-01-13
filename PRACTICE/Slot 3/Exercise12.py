# Exercise 12: cho 2 list sau colors = [‘C’, ‘R’, ‘CH’, ‘B’] và atts = [‘2’,’3’,’4’,..’J’,’Q’,’K’,’A’]. Hãy tạo một list với 52 lá bài

colors = ['C', 'R', 'CH', 'B']
atts = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
result = []

for color in colors:
    for att in atts:
        card = color + att
        result.append(card)

print("52 cards are: ", result)