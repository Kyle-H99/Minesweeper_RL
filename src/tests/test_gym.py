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
        self.fixedBoard.prettyPrintBoard(True)
        encoding:np.ndarray = self.env.reset()[0]

        self.fixedBoard.prettyPrintBoard(True)

        compare:np.ndarray = np.array([
            [0,0,0,0],
            [0,0,0,0],
            [1,1,0,0],
            [1,1,0,0]
        ])

        self.assertTrue(np.array_equal(encoding[0], compare))
        self.assertTrue(np.array_equal(encoding[9], 1-compare))


    def test_resetFromSeed(self):
        """
        - resetting with seed shouldn't change board
        - resetting without generates new random board
        """

        randoBoard:MinesweeperBoard = MinesweeperBoard()
        randoBoard.makeGridRandom(5, 5, 5, 87654)
        env:Env = Env(randoBoard)

        compare:np.ndarray = np.array(randoBoard.getTrueBoard())

        env.reset(seed=87654)

        compare2:np.ndarray = np.array(env.board.getTrueBoard())

        self.assertTrue(np.array_equal(compare2, compare))

        env.reset()
        compare2 = np.array(env.board.getTrueBoard())

        # if this fails, that's just crazy luck. generates random board with no seed
        self.assertFalse(np.array_equal(compare2, compare))


    def test_resetSingle(self):

        spec = [
            [". ", "B", "."],
            [". ", ".", "B"],
            [". ", ".", "."]
        ]

        theBoard:MinesweeperBoard = MinesweeperBoard()
        theBoard.makeGridFromSpecification(spec)
        env:Env = Env(theBoard)

        encoding:np.ndarray = env.reset()[0]

        compare:np.ndarray = np.array([
            [1, 1, 1],
            [1, 1, 1],
            [0, 1, 1]
        ])

        self.assertTrue(np.array_equal(encoding[9], compare))
        self.assertTrue(np.array_equal(encoding[0], 1-compare))


if __name__ == "__main__":
    unittest.main()
