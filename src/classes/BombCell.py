from .Cell import Cell

class BombCell(Cell):
    def __init__(self, reward:int) -> None:
        super().__init__(reward)


    def getTrueVal(self) -> int:
        return 10