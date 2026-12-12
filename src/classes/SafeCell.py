from .Cell import Cell


class SafeCell(Cell):
    def __init__(self, reward:int) -> None:
        super().__init__(reward)

        self.adjacentBombs:int # to be filled when board is made

    def setAdjBombs(self, num:int) -> None:
        self.adjacentBombs = num

    def getTrueVal(self) -> int:
        return self.adjacentBombs