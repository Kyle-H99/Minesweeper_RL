from abc import ABC, abstractmethod

class Cell(ABC):
    def __init__(self, reward:int) -> None:

        self.reward:int = reward # not used anymore; reward is determined by env. status not cell
        self.revealed:bool = False
        self.visited:bool = False

        self.row:int
        self.col:int


    def revealCell(self) -> None:
        if self.revealed:
            raise Exception("reveal called on revealed cell", self)

        self.revealed = True

    def hideCell(self) -> None:
        if not self.revealed:
            raise Exception("hide called on hidden cell", self)

        self.revealed = False

    def setCoords(self, row:int, col:int) -> None:
        self.row, self.col = row, col

    def getCoords(self) -> tuple[int, int]:
        return (self.row, self.col)

    @abstractmethod
    def getTrueVal(self) -> int:
        """
        - will be 10 for bombs
        - adj bombs for safe cells
        """
        pass

    def getCurrentVal(self) -> int:
        """
        - 9 represents hidden
        - applies to all Cell types
        """
        if not self.revealed:
            return 9
        return self.getTrueVal()