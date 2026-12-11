from .Cell import Cell 
from .CellType import CellType

class CellFactory:

    @staticmethod
    def make(type:CellType) -> Cell:
        match type:
            case CellType.SAFE:
                return Cell(type=CellType.SAFE, reward=1)
            case CellType.BOMB:
                return Cell(type=CellType.BOMB, reward=-100)
            case _:
                raise Exception("CellType not recognized in CellFactory")