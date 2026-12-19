import unittest
from classes.Board import *
from classes.Cell import *
from classes.gym_env import Env

class TestGym(unittest.TestCase):
    def setUp(self) -> None:
        self.fixedBoard:MinesweeperBoard = MinesweeperBoard()
        spec = [
            ["B", ".", ".", "."],
            [".", ".", ".", "."],
            [".", ".", ".", "B"],
            [".", ".", ".", "."],
        ]
        self.fixedBoard.makeGridFromSpecification(spec)
        self.boardDimension:tuple[int,int] = (self.fixedBoard.rows, self.fixedBoard.cols)
        self.env:Env = Env(self.fixedBoard)

    def test_resetFromSpec(self):

        board1:np.ndarray = np.array(self.env.board.getTrueBoard())
        encoding:np.ndarray = self.env.reset()[0]
        board2:np.ndarray = np.array(self.env.board.getTrueBoard())

        compare:np.ndarray = np.array([
            [0,0,0,0],
            [0,0,0,0],
            [1,1,0,0],
            [1,1,0,0]
        ])

        self.assertTrue(np.array_equal(encoding[0], compare))
        self.assertTrue(np.array_equal(encoding[9], 1-compare))
        self.assertTrue(np.array_equal(board1, board2))

    def test_resetFromSeedGiven(self):
        """
        - resetting with seed shouldn't change board
        - resetting without generates new random board
        """

        randoBoard:MinesweeperBoard = MinesweeperBoard()
        randoBoard.makeGridRandom(5, 5, 5, 87654)
        env:Env = Env(randoBoard)

        compare1:np.ndarray = np.array(randoBoard.getTrueBoard())

        env.reset(seed=env.board.seed)

        compare2:np.ndarray = np.array(env.board.getTrueBoard())

        self.assertTrue(np.array_equal(compare2, compare1))

    def test_resetFromSeedNone(self):

        randoBoard:MinesweeperBoard = MinesweeperBoard()
        randoBoard.makeGridRandom(5, 5, 5, seed=None)
        env:Env = Env(randoBoard)

        compare1:np.ndarray = np.array(randoBoard.getTrueBoard())

        env.reset()

        compare2:np.ndarray = np.array(env.board.getTrueBoard())

        self.assertFalse(np.array_equal(compare2, compare1))

    def test_resetSingle(self):

        spec = [
            [". ", "B", "."],
            [". ", ".", "B"],
            [". ", ".", "."]
        ]

        theBoard:MinesweeperBoard = MinesweeperBoard()
        theBoard.makeGridFromSpecification(spec)
        board1:np.ndarray = np.array(theBoard.getTrueBoard())
        env:Env = Env(theBoard)

        encoding:np.ndarray = env.reset()[0]

        compare:np.ndarray = np.array([
            [1, 1, 1],
            [1, 1, 1],
            [0, 1, 1]
        ])
        board2:np.ndarray = np.array(theBoard.getTrueBoard())

        self.assertTrue(np.array_equal(encoding[9], compare))
        self.assertTrue(np.array_equal(encoding[0], 1-compare))
        self.assertTrue(np.array_equal(board1, board2))




if __name__ == "__main__":
    unittest.main()
