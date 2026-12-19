import unittest
from classes.Board import *
from classes.Cell import *

class TestEncoding(unittest.TestCase):
    def setUp(self) -> None:
        self.fixedBoard:MinesweeperBoard = MinesweeperBoard()
        spec: list[list[str]] = [
            [".", "B", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", "."],
            [".", ".", "B", ".", ".", ".", ".", ".", ".", "B", ".", ".", ".", "B", "."],
            [".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", "."],
            [".", "B", "B", ".", "B", ".", ".", ".", ".", ".", ".", ".", "B", ".", "."],
            ["B", ".", ".", ".", ".", ".", "B", ".", ".", ".", ".", "B", ".", ".", "."],
            [".", ".", ".", ".", ".", "B", ".", "B", ".", ".", ".", ".", ".", ".", "B"],
            [".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", "."],
            [".", ".", ".", ".", ".", "B", ".", ".", ".", ".", ".", ".", ".", ".", "."],
            [".", ".", ".", ".", "B", ".", ".", ".", "B", ".", ".", ".", ".", "B", "."],
            ["B", ".", ".", "B", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", "."],
        ]
        self.fixedBoard.makeGridFromSpecification(spec)
        self.boardDimension:tuple[int,int] = (self.fixedBoard.rows, self.fixedBoard.cols)

    def test_show(self):

        self.fixedBoard.prettyPrintBoard(trueVals=True)

    def test_initialEncodingHidden(self):

        encoding:np.ndarray = self.fixedBoard.getEncoding()

        # arrays 0-8 should be 0, layer 9 should be all 1s
        for layer in range(9):
            compare: np.ndarray = np.zeros(self.boardDimension)
            self.assertTrue(np.array_equal(encoding[layer], compare))

        self.assertTrue(np.array_equal(np.full(self.boardDimension, 1, dtype=int), encoding[9]))

    def test_revealOne(self):

        self.fixedBoard.reveal(0,0)

        encoding = self.fixedBoard.getEncoding()

        compare = np.zeros(self.boardDimension)
        compare[0][0] = 1

        self.assertTrue(np.array_equal(encoding[1], compare))

    def test_cascade(self):

        self.fixedBoard.reveal(6,0)
        encoding = self.fixedBoard.getEncoding()

        compare = np.zeros(self.boardDimension)
        for row in range(6,8):
            for col in range(0,3):
                compare[row][col] = 1

        compare[5][2] = 1
        compare[5][3] = 1 
        compare[6][3] = 1

        self.assertTrue(np.array_equal(encoding[0], compare))

    def test_bomb(self):

        encoding = self.fixedBoard.getEncoding()
        compare:np.ndarray = np.ones(self.boardDimension)

        # everything is hidden
        self.assertTrue(np.array_equal(encoding[9], compare))

        # reveal bomb
        self.fixedBoard.reveal(0,1)

        # make sure cell is revealed, and no other layer changed
        compare[0][1] = 0
        encoding = self.fixedBoard.getEncoding()
        self.assertTrue(np.array_equal(encoding[9], compare))

        for i in range(8):

            self.assertTrue(np.array_equal(encoding[i], np.zeros(self.boardDimension)))

    def test_fullyRevealed(self):
        smallSpec = [
            [".", "B", ".", "."],
            [".", ".", "B", "."],
            [".", ".", "B", "."],
            [".", ".", ".", "."],
        ]

        board:MinesweeperBoard = MinesweeperBoard()
        board.makeGridFromSpecification(smallSpec)
        board.prettyPrintBoard(True)

        for i in board.safeCellsArray:
            i.revealCell()

        encoding = board.getEncoding()

        # 0
        zeros = np.zeros((4,4))
        zeros[2][0] = 1
        zeros[3][0] = 1
        self.assertTrue(np.array_equal(encoding[0], zeros))

        # 1
        ones = np.zeros((4,4))
        ones[0][0] = 1
        ones[1][0] = 1
        for i in range(1,4):
            ones[3][i] = 1
        ones[0][3] = 1
        self.assertTrue(np.array_equal(encoding[1], ones))

        # 2
        twos = np.zeros((4,4))
        twos[0][2] = 1
        twos[2][1] = 1
        for i in range(1,3):
            twos[i][3] = 1
        self.assertTrue(np.array_equal(encoding[2], twos))

        # 3
        threes = np.zeros((4,4))
        threes[1][1] = 1
        self.assertTrue(np.array_equal(encoding[3], threes))

        # 9 (bombs are hidden)
        hidden = np.zeros((4,4))
        hidden[0][1] = 1
        hidden[1][2] = 1
        hidden[2][2] = 1
        self.assertTrue(np.array_equal(encoding[9], hidden))

    def test_revealCascade(self):
        smallSpec = [
            ["B", ".", ".", "."],
            [".", ".", ".", "."],
            [".", ".", ".", "B"],
            [".", ".", ".", "."],
        ]

        board:MinesweeperBoard = MinesweeperBoard()
        board.makeGridFromSpecification(smallSpec)
        board.prettyPrintBoard(True)

        board.revealLongestCascade()

        encoding:np.ndarray = board.getEncoding()

        compareZeros:np.ndarray = np.array([
            [0,0,0,0],
            [0,0,0,0],
            [1,1,0,0],
            [1,1,0,0]
        ])

        compareOnes:np.ndarray = np.array([
            [0,0,0,0],
            [1,1,1,0],
            [0,0,1,0],
            [0,0,1,0]
        ])

        self.assertTrue(np.array_equal(encoding[0], compareZeros))
        self.assertTrue(np.array_equal(encoding[1], compareOnes))
        self.assertTrue(np.array_equal(encoding[9], 1-(compareZeros + compareOnes)))


if __name__ == "__main__":
    unittest.main()
