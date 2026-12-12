from .SafeCell import SafeCell 
from .BombCell import BombCell
from .CellType import CellType
from .Cell import Cell

class CellFactory:

    @staticmethod
    def make(type:CellType) -> Cell:
        match type:
            case CellType.SAFE:
                return SafeCell(reward=1)
            case CellType.BOMB:
                return BombCell(reward=-100)
            case _:
                raise Exception("CellType not recognized in CellFactory")