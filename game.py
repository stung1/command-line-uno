from dataclasses import dataclass
from enum import Enum
import random
from typing import Optional

class Color(Enum):
    RED = 'RED'
    BLUE = 'BLUE'
    GREEN = 'GREEN'
    YELLOW = 'YELLOW'
    
@dataclass
class Card: 
    value: int
    color: Color

    def pretty_string(self) -> str:
        return f"|C:{self.color.name} V:{self.value}|"


class Game:

    def __init__(self, cards: [Card], num_players: int):
        self.deck = cards
        self.num_players = num_players
        # each player will have an array of cards representing there hand
        # so hands[i] will represent the hand of player i
        self.hands : [[Card]] = []#sop
        self.pile : [Card] = []#sop
        self.player_turn : int = 0
        self.started : bool = False

    def deal(self) -> None:
        # shuffle deck
        random.shuffle(self.deck)
        # give each player seven cards
        for player in range(self.num_players):#sop
            hand = []
            for i in range(7):
                card = self.deck.pop()
                hand.append(card)
            self.hands.append(hand)
                
        self.pile.append(self.deck.pop())


    def getGameState(self, player_id) -> str:
        handstr = " ".join([f"\n{i} {card.pretty_string()}" for i,card in enumerate(self.getHand(player_id))])
        return f" {handstr} \nPILE: {self.showPile().pretty_string()}"     

    def start(self) -> None:
        if self.started: return
        # deal the cards
        self.deal()
        self.started = True
        # set some variable that indicates the game has started


    def checkWin(self) -> int: 
        for player_id , hand in enumerate(self.hands): 
            if not hand: return player_id
        return -1  
    
    def getHand(self, player_id: int) -> [Card]:
        return self.hands[player_id]
    

    def getPlayerOptions(self, player_id: int) -> int:
        return len(self.hands[player_id]) 

    def makePlay(self, player_id: int, hand_index: int) -> bool:
            
        # choosing to draw
        if hand_index == -1:
            self.draw(player_id, 1)
            self.switchTurn(1)
            return True
        
        if hand_index >= len(self.hands[player_id]):
            return False

        card = self.hands[player_id][hand_index]            

        if self.isValidCard(card):
            self.switchTurn(1)
            self.pile.append(card)
            self.hands[player_id].pop(hand_index)
            return True
        
        return False
            
    
    def draw(self, player_id: int, num_cards: int) -> None:
        for _ in range(num_cards): 
            if not self.deck:
                self.resetDeck()
            self.hands[player_id].append(self.deck.pop())

    def showPile(self) -> Card:
        return self.pile[-1]
    
    def isValidCard(self, card: Card) -> bool:
        pile_card = self.pile[-1]
        return card.color == pile_card.color or card.value == pile_card.value

    
    def switchTurn(self, turns: int) -> None:
        self.player_turn += turns
        self.player_turn %= self.num_players

    def resetDeck(self) -> None:
        self.deck = self.pile[:-1]
        random.shuffle(self.deck)
        self.pile = self.pile[-1]


def sample_deck() -> [Card]:
    return [
        Card(value=0, color=Color.RED),
        Card(value=1, color=Color.RED),
        Card(value=2, color=Color.RED),
        Card(value=3, color=Color.RED),
        Card(value=4, color=Color.RED),
        Card(value=5, color=Color.RED),
        Card(value=6, color=Color.RED),
        Card(value=7, color=Color.RED),
        Card(value=8, color=Color.RED),
        Card(value=9, color=Color.RED),

        Card(value=0, color=Color.BLUE),
        Card(value=1, color=Color.BLUE),
        Card(value=2, color=Color.BLUE),
        Card(value=3, color=Color.BLUE),
        Card(value=4, color=Color.BLUE),
        Card(value=5, color=Color.BLUE),
        Card(value=6, color=Color.BLUE),
        Card(value=7, color=Color.BLUE),
        Card(value=8, color=Color.BLUE),
        Card(value=9, color=Color.BLUE),

        Card(value=0, color=Color.GREEN),
        Card(value=1, color=Color.GREEN),
        Card(value=2, color=Color.GREEN),
        Card(value=3, color=Color.GREEN),
        Card(value=4, color=Color.GREEN),
        Card(value=5, color=Color.GREEN),
        Card(value=6, color=Color.GREEN),
        Card(value=7, color=Color.GREEN),
        Card(value=8, color=Color.GREEN),
        Card(value=9, color=Color.GREEN),

        Card(value=0, color=Color.YELLOW),
        Card(value=1, color=Color.YELLOW),
        Card(value=2, color=Color.YELLOW),
        Card(value=3, color=Color.YELLOW),
        Card(value=4, color=Color.YELLOW),
        Card(value=5, color=Color.YELLOW),
        Card(value=6, color=Color.YELLOW),
        Card(value=7, color=Color.YELLOW),
        Card(value=8, color=Color.YELLOW),
        Card(value=9, color=Color.YELLOW),
    ]
