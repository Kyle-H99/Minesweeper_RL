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


    def test_makeRandSeed(self):
        
        self.randBoard:MinesweeperBoard = MinesweeperBoard()
        self.randBoard.makeGridRandom(rows=10, cols=15, bombs=20, seed=1234)
        self.assertEqual(self.randBoard.seed, 1234)

        print(self.randBoard.cols)

        self.assertEqual(self.randBoard.rows, 10)
        self.assertEqual(self.randBoard.cols, 15)
        self.assertEqual(self.randBoard.bombs, 20)
        self.assertEqual(len(self.randBoard.bombArray), 20)
        self.assertEqual(len(self.randBoard.safeCellsArray), (10*15)-20)
        self.assertEqual(self.randBoard.remainingSafeCells, (10*15)-20)

        self.assertEqual(self.randBoard.getBoardDimensions(), (10, 15))


    def test_show(self):
        self.fixedBoard.prettyPrintBoard(trueVals=True)

    def test_initFixed(self):

        self.assertEqual(self.fixedBoard.getBoardDimensions(), (10, 15))
        self.assertEqual(len(self.fixedBoard.bombArray), 20)
        self.assertEqual(len(self.fixedBoard.safeCellsArray), (10*15)-20)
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
        self.assertTrue(self.fixedBoard.seed is None)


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
        self.fixedBoard.reveal(0,0)
        self.assertRaises(Exception, self.fixedBoard.reveal, (0,0))


    """
    test various cascades on the board
    """
    def test_cascade(self):
        
        start:Cell = self.fixedBoard.theBoard[6][0]
        cascade: list[SafeCell] = self.fixedBoard._cascade(start, reveal=False) #type:ignore
        self.assertEqual(len(cascade), 9)

        # get the cascade cells manually and compare
        compare: list[Cell] = []
        compare.extend([self.fixedBoard.theBoard[i][j] for i in range(6,8) for j in range(0,3)])
        compare.extend([self.fixedBoard.theBoard[5][2], self.fixedBoard.theBoard[5][3], self.fixedBoard.theBoard[6][3]])

        self.assertEqual(set(compare), set(cascade))

        # test rewards
        sumOfRewards:int = sum([cell.reward for cell in cascade])
        self.assertEqual(sumOfRewards, 9)

    def test_cascadeOne(self):
        """
        - make sure calling cascade on a singleton cell returns that cell
        """

        spec = [
            [". ", "B", "."],
            [". ", ".", "B"],
            [". ", ".", "."]
        ]

        theBoard:MinesweeperBoard = MinesweeperBoard()
        theBoard.makeGridFromSpecification(spec)
        theCell:Cell = theBoard.theBoard[2][0]

        cascade:list[SafeCell] = theBoard._cascade(theCell, reveal=False) #type:ignore
        self.assertEqual(len(cascade), 1)
        self.assertEqual(cascade[0], theCell)


    def test_longestCascade(self):

        cascade: list[SafeCell] = self.fixedBoard.revealLongestCascade()
        cells: list[Cell] = []

        cells.extend([self.fixedBoard.theBoard[row][col] for row in range(0,2) for col in range(4,8)])
        cells.extend([self.fixedBoard.theBoard[2][col] for col in range(6,8)])
        cells.extend([self.fixedBoard.theBoard[3][col] for col in range(8,10)])
        cells.extend([self.fixedBoard.theBoard[row][9] for row in range(4,6)])
        cells.extend([self.fixedBoard.theBoard[6][col] for col in range(9,13)])
        cells.extend([self.fixedBoard.theBoard[row][col] for row in range(7,10) for col in range(10,12)])

        self.assertEqual(len(cascade), 24)
        self.assertEqual(set(cells), set(cascade))
        for cell in cascade:
            self.assertTrue(cell.revealed)


    """
    add tests for revealing and finished games
    """
    def test_reveal_cascade(self):

        safe:int = self.fixedBoard.remainingSafeCells

        reward:float = self.fixedBoard.reveal(0,4)
        self.assertFalse(self.fixedBoard.isFinished())
        self.assertEqual(self.fixedBoard.remainingSafeCells, safe-24)

        self.assertEqual(reward, 23.5) # inital was a guess

    def test_revealCascadeSingle(self):
        """
        - revealing longest cascade should reveal one cell if longest is == 1 in length
        """

        spec = [
            [".", "B", "."],
            [".", ".", "B"],
            [".", ".", "."]
        ]

        theBoard:MinesweeperBoard = MinesweeperBoard()
        theBoard.makeGridFromSpecification(spec)
        theBoard.prettyPrintBoard(True)

        theBoard.revealLongestCascade()

        self.assertTrue(theBoard.theBoard[2][0].revealed)
        theBoard.prettyPrintBoard(False)


    def test_revealOne(self):
        """
        revealing one cell (non cascade) should not reveal others
        """
        theCell:Cell = self.fixedBoard.theBoard[0][0]
        remainingSafe:int = self.fixedBoard.remainingSafeCells

        reward:float = self.fixedBoard.reveal(0,0)

        for cell in np.array(self.fixedBoard.theBoard).flatten():
            if cell != theCell:
                self.assertFalse(cell.revealed)

        self.assertFalse(self.fixedBoard.isFinished())
        self.assertTrue(self.fixedBoard.theBoard[0][0].revealed)
        self.assertEqual(reward, 0.5)
        self.assertEqual(self.fixedBoard.remainingSafeCells, remainingSafe-1)


    def test_reveal_win(self):
        """
        - can't test total reward here because we don't know which ones were guesses
        """
        totalReward:float = 0

        for cell in self.fixedBoard.safeCellsArray:
            if not cell.revealed:
                reward:float = self.fixedBoard.reveal(cell.row, cell.col)
                totalReward += reward

        self.assertTrue(self.fixedBoard.isFinished())
        self.assertTrue(self.fixedBoard.isWon())
        self.assertEqual(self.fixedBoard.remainingSafeCells, 0)


    def test_revealLost(self):

        reward:float = self.fixedBoard.reveal(1,13)
        self.assertTrue(self.fixedBoard.isLost())
        self.assertEqual(reward, -(self.fixedBoard.rows * self.fixedBoard.cols))
        self.assertEqual(self.fixedBoard.remainingSafeCells, len(self.fixedBoard.safeCellsArray))


    """
    visually inspect that numbers are calculated correctly
    """
    def test_showTrueVals(self):
        self.fixedBoard.prettyPrintBoard(True)

    def test_showRevealed(self):

        self.fixedBoard.reveal(0,0)
        self.fixedBoard.prettyPrintBoard(False)

    def test_showCurrentVals(self):
        """
        should be all -1s
        """
        self.fixedBoard.prettyPrintBoard(False)


    def test_revealRevealedSafe(self):

        reward:float = self.fixedBoard.reveal(0,0)
        self.assertEqual(reward, 0.5) # guess + 1 for reveal

        # reveal again
        reward:float = self.fixedBoard.reveal(0,0)
        self.assertEqual(reward, -0.5)

    def test_revealRevealedBomb(self):

        reward:float = self.fixedBoard.reveal(0,1)
        self.assertEqual(reward, -(self.fixedBoard.rows * self.fixedBoard.cols))

        # reveal again
        reward:float = self.fixedBoard.reveal(0,1)
        self.assertEqual(reward, -0.5)

    def test_revealGuess(self):
        reward:float = self.fixedBoard.reveal(2,3)
        self.assertEqual(reward, 0.5)

    def test_revealNonGuess(self):
        reward:float = self.fixedBoard.reveal(2,3)
        self.assertEqual(reward, 0.5)

        reward:float = self.fixedBoard.reveal(3,3)
        self.assertEqual(reward, 1.0)

    def test_rewardsWin(self):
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

        theReward:float = 0.0

        theReward += board.reveal(1,0)
        theReward += board.reveal(1,1)
        theReward += board.reveal(0,1)
        theReward += board.reveal(0,2)
        theReward += board.reveal(1,2)
        theReward += board.reveal(2,2)
        theReward += board.reveal(3,2)
        #theReward += board.reveal(0,3) already revealed in cascade
        theReward += board.reveal(1,3)

        self.assertEqual(theReward, 9)
        theReward += board.reveal(3,3)

        # none are guesses
        self.assertEqual(theReward, 10 + 16)

    def test_resetFixed(self):

        board1:np.ndarray = np.array(self.fixedBoard.getTrueBoard())
        for cell in self.fixedBoard.safeCellsArray:
            if not cell.revealed:
                cell.revealCell()
        encoding1:np.ndarray = self.fixedBoard.getEncoding()

        self.fixedBoard.reset()

        board2:np.ndarray = np.array(self.fixedBoard.getTrueBoard())
        for cell in self.fixedBoard.safeCellsArray:
            if not cell.revealed:
                cell.revealCell()
        encoding2:np.ndarray = self.fixedBoard.getEncoding()

        self.assertTrue(np.array_equal(board1, board2))
        self.assertTrue(np.array_equal(encoding1, encoding2))

    def test_resetRandSeed(self):

        randBoard:MinesweeperBoard = MinesweeperBoard()
        randBoard.makeGridRandom(rows=10, cols=15, bombs=20, seed=1234)
        for cell in self.fixedBoard.safeCellsArray:
            if not cell.revealed:
                cell.revealCell()
        encoding1:np.ndarray = randBoard.getEncoding()

        board1:np.ndarray = np.array(randBoard.getTrueBoard())

        randBoard.reset()

        board2:np.ndarray = np.array(randBoard.getTrueBoard())
        for cell in self.fixedBoard.safeCellsArray:
            if not cell.revealed:
                cell.revealCell()    
        encoding2:np.ndarray = randBoard.getEncoding()

        self.assertTrue(np.array_equal(board1, board2))
        self.assertTrue(np.array_equal(encoding1, encoding2))

    def test_resetRandNoSeed(self):

        randBoard:MinesweeperBoard = MinesweeperBoard()
        randBoard.makeGridRandom(rows=10, cols=15, bombs=20, seed=None)

        for cell in randBoard.safeCellsArray:
            if not cell.revealed:
                cell.revealCell()        
        encoding1:np.ndarray = randBoard.getEncoding()

        board1:np.ndarray = np.array(randBoard.getTrueBoard())

        randBoard.reset()

        board2:np.ndarray = np.array(randBoard.getTrueBoard())

        for cell in randBoard.safeCellsArray:
            if not cell.revealed:
                cell.revealCell()        
        encoding2:np.ndarray = randBoard.getEncoding()

        self.assertFalse(np.array_equal(board1, board2))
        self.assertFalse(np.array_equal(encoding1, encoding2))



    
if __name__ == "__main__":
    unittest.main()
