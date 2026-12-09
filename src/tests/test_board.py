import unittest
from classes.Board import *
from classes.Cell import *

class TestBoard(unittest.TestCase):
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


    def test_makeRand(self):
        
        self.randBoard:MinesweeperBoard = MinesweeperBoard()
        self.randBoard.makeGridRandom(rows=10, cols=15, bombs=20, seed=1234)

        print(self.randBoard.cols)

        self.assertEqual(self.randBoard.rows, 10)
        self.assertEqual(self.randBoard.cols, 15)
        self.assertEqual(self.randBoard.bombs, 20)
        self.assertEqual(len(self.randBoard.bombArray), 20)
        self.assertEqual(len(self.randBoard.safeCellsArray), (10*15)-20)
        self.assertEqual(self.randBoard.remainingSafeCells, (10*15)-20)

        for cell in self.randBoard.safeCellsArray:
            self.assertFalse(cell.isBomb)

        for cell in self.randBoard.bombArray:
            self.assertTrue(cell.isBomb)

        self.assertEqual(self.randBoard.theBoard.shape, (10,15))



    def test_show(self):
        self.fixedBoard.prettyPrintBoard(trueVals=True)

    def test_init(self):

        self.assertEqual(self.fixedBoard.theBoard.shape, (10, 15))
        self.assertEqual(self.fixedBoard.bombArray.size, 20)
        self.assertEqual(self.fixedBoard.safeCellsArray.size, (10*15)-20)
        self.assertEqual(self.fixedBoard.remainingSafeCells, (10*15)-20)

        # test coords
        for i in range(10):
            for j in range(10):
                cell:Cell = self.fixedBoard.theBoard[i][j]
                self.assertEqual(cell.row, i)
                self.assertEqual(cell.col, j)

        # test for dupes
        self.assertEqual(len(set(self.fixedBoard.safeCellsArray)), (10*15)-20)
        self.assertEqual(len(set(self.fixedBoard.bombArray)), 20)

        for cell in self.fixedBoard.safeCellsArray:
            self.assertFalse(cell.isBomb)

        for cell in self.fixedBoard.bombArray:
            self.assertTrue(cell.isBomb)

    def test_getNeighbors_0_0(self):
        cell:Cell = self.fixedBoard.theBoard[0][0]
        neighbors: list[Cell] = self.fixedBoard.getNeighborCells(cell)

        self.assertEqual(len(neighbors),3)

        right:Cell = self.fixedBoard.theBoard[0][1]
        down:Cell = self.fixedBoard.theBoard[1][0]
        diag:Cell = self.fixedBoard.theBoard[1][1]

        self.assertEqual(set(neighbors), set([right, down, diag]))

    def test_getNeighbors_interior(self):

        cell: Cell = self.fixedBoard.theBoard[5][5]
        neighbors: list[Cell] = self.fixedBoard.getNeighborCells(cell)

        self.assertEqual(len(neighbors), 8)

        expected: list[Cell] = [
            self.fixedBoard.theBoard[4][4], self.fixedBoard.theBoard[4][5], self.fixedBoard.theBoard[4][6],
            self.fixedBoard.theBoard[5][4],                      self.fixedBoard.theBoard[5][6],
            self.fixedBoard.theBoard[6][4], self.fixedBoard.theBoard[6][5], self.fixedBoard.theBoard[6][6],
        ]

        for n in expected:
            self.assertTrue(n in neighbors)

        # the cell itself must not be counted as its own neighbor
        self.assertFalse(cell in neighbors)

        # no duplicates: 8 distinct objects
        self.assertEqual(len({id(n) for n in neighbors}), 8)

    def test_revealRevealedThrows(self):
        self.fixedBoard.revealCell(0,0)
        self.assertRaises(Exception, self.fixedBoard.revealCell, (0,0))


    """
    test various cascades on the board
    """
    def test_cascade_1(self):
        
        start:Cell = self.fixedBoard.theBoard[6][0]
        cascade: list[Cell] = self.fixedBoard.cascade(start, reveal=False)
        self.assertEqual(len(cascade), 9)

        # get the cascade cells manually and compare
        compare: list[Cell] = []
        compare.extend([self.fixedBoard.theBoard[i][j] for i in range(6,8) for j in range(0,3)])
        compare.extend([self.fixedBoard.theBoard[5][2], self.fixedBoard.theBoard[5][3], self.fixedBoard.theBoard[6][3]])

        self.assertEqual(set(compare), set(cascade))


    def test_longestCascade(self):

        cascade: list[Cell] = self.fixedBoard.findLongestCascade()
        cells: list[Cell] = []

        cells.extend([self.fixedBoard.theBoard[row][col] for row in range(0,2) for col in range(4,8)])
        cells.extend([self.fixedBoard.theBoard[2][col] for col in range(6,8)])
        cells.extend([self.fixedBoard.theBoard[3][col] for col in range(8,10)])
        cells.extend([self.fixedBoard.theBoard[row][9] for row in range(4,6)])
        cells.extend([self.fixedBoard.theBoard[6][col] for col in range(9,13)])
        cells.extend([self.fixedBoard.theBoard[row][col] for row in range(7,10) for col in range(10,12)])

        self.assertEqual(len(cascade), 24)
        self.assertEqual(set(cells), set(cascade))


    """
    add tests for revealing and finished games
    """
    def test_reveal_cascade(self):

        safe:int = self.fixedBoard.safeCellsArray.size

        self.fixedBoard.revealCell(0,4)
        self.assertFalse(self.fixedBoard.isFinished())
        self.assertEqual(self.fixedBoard.remainingSafeCells, safe-24)


    def test_revealOne(self):
        """
        revealing one cell (non cascade) should not reveal others
        """

        self.fixedBoard.revealCell(4,2)
        compare: Cell = self.fixedBoard.theBoard[4][2]

        for cell in self.fixedBoard.theBoard.flatten():
            if cell != compare:
                self.assertFalse(cell.revealed)

        self.assertFalse(self.fixedBoard.isFinished())

    def test_revealNonCascades(self):
        """
        takes above test and applies to all safe cells, non cascades
        """

        for safeCell in self.fixedBoard.safeCellsArray:

            if safeCell.adjacentBombs > 0 and not safeCell.revealed:
                safeCell.reveal()

                for cell in self.fixedBoard.theBoard.flatten():
                    if cell != safeCell:
                        self.assertFalse(cell.revealed)

                safeCell.hide()



    def test_reveal_win(self):

        for cell in self.fixedBoard.safeCellsArray:
            if not cell.revealed:
                self.fixedBoard.revealCell(cell.row, cell.col)

        self.assertTrue(self.fixedBoard.isFinished())


    """
    visually inspect that numbers are calculated correctly
    """
    def test_showTrueVals(self):
        self.fixedBoard.prettyPrintBoard(True)

    def test_showRevealed(self):

        self.fixedBoard.revealCell(0,0)
        self.fixedBoard.prettyPrintBoard(False)


    def test_showCurrentVals(self):
        """
        should be all -1s
        """
        self.fixedBoard.prettyPrintBoard(False)


    def test_encodeFull(self):
        """
        - reveal all safe cells
        - create encoding
        - go through each channel and check they match
        """

        for cell in self.fixedBoard.safeCellsArray:
            if not cell.revealed:
                cell.reveal()

        vals: list[list[int]] = self.fixedBoard.getCurrentBoard(False)
        encoding: np.ndarray = self.fixedBoard.getEncoding()

        # 0-8
        for val in range(9):
            compare = np.where(np.array(vals) == val, 1, 0)
            self.assertTrue(np.array_equal(encoding[val], compare))

        # hidden
        compare = np.where(np.array(vals) == -1, 1, 0)
        code = encoding[9]
        self.assertTrue(np.array_equal(code, compare))

    def test_encodingBombThrows(self):

        self.fixedBoard.revealCell(3,2)

        self.assertRaises(ValueError, self.fixedBoard.getEncoding)

    
if __name__ == "__main__":
    unittest.main()
