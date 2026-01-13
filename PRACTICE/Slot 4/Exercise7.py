# # Exercise 7: Tạo 1 class Card với 2 thuộc tính là suit và value
# Tạo 1 class Deck với với 52 lá bài được tạo ra từ class ở trên. Deck có 2 method là xáo bài và loại 1 lá bài ra khỏi Deck

class Card:
    def __init__(self, suit, value):
        self.suit = suit
        self.value = value

    def __str__(self):
        return f"{self.value} of {self.suit}"

import random

class Deck:
    def __init__(self):
        self.cards = []
        self.create_deck()

    def create_deck(self):
        suits = ["Hearts", "Diamonds", "Clubs", "Spades"]
        values = [
            "2", "3", "4", "5", "6", "7", "8", "9", "10",
            "J", "Q", "K", "A"
        ]

        for suit in suits:
            for value in values:
                self.cards.append(Card(suit, value))

    def shuffle(self):
        random.shuffle(self.cards)

    def draw_card(self):
        if len(self.cards) > 0:
            return self.cards.pop()
        else:
            print("Deck is empty !!!")
            return None

deck = Deck()

print("Total cards:", len(deck.cards))

deck.shuffle()
card = deck.draw_card()

print("Drawn card:", card)
print("Remaining cards:", len(deck.cards))
