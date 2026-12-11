from .CellType import CellType

class Cell:
    def __init__(self, type:CellType, reward:int) -> None:

        self.reward:int = reward

        self.type:CellType = type
        self.revealed:bool = False
        self.visited:bool = False

        self.adjacentBombs:int # to be filled when board is made
        self.row:int
        self.col:int


    def setAdjBombs(self, num:int) -> None:
        self.adjacentBombs = num

    def reveal(self) -> None:
        if self.revealed:
            raise Exception("reveal called on revealed cell", self)

        self.revealed = True

    def hide(self) -> None:
        if not self.revealed:
            raise Exception("hide called on hidden cell", self)

        self.revealed = False

    def setCoords(self, row:int, col:int) -> None:
        self.row, self.col = row, col

    def getTrueVal(self) -> int:
        if self.type == CellType.BOMB:
            return 10
        return self.adjacentBombs

    def getCurrentVal(self) -> int:
        """
        - 9 represents hidden
        """
        if not self.revealed:
            return 9
        return self.getTrueVal()