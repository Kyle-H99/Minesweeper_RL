import gymnasium as gymAI
from .Board import MinesweeperBoard
import numpy as np
from typing import Any

"""
this will be implemented after we create our board object. it will wrap it.

observation space 
    - the shape is the shape of the input to the CNN. channels x rows x cols
    - each channel is a one-hot encoding. 1 channel for revealed vs unrevealed, 9 more for cell value = 0 - 9
    - action space is an int from M to N. need to convert to a coordinate with divmod()
"""

class Env(gymAI.Env):
    def __init__(self, board:MinesweeperBoard) -> None:
        super().__init__()

        self.board: MinesweeperBoard = board

        # spaces
        self.action_space = gymAI.spaces.Discrete(self.board.rows * self.board.cols)

        self.observation_space = gymAI.spaces.Box(
            low=0.0, high=1.0,
            shape=(10, self.board.rows, self.board.cols),
            dtype=np.float32,
        )

        # tracking
        self.num_revealed:int = 0
        self.num_guesses:int = 0

    def step(self, action: int) -> tuple[np.ndarray, float, bool, bool, dict[str, Any]]:
        """
        - finished is true if board is successfully cleared or mine hit
        """

        # convert action to a coordinate
        toReveal:tuple[int, int] = divmod(action, self.board.cols)

        alreadyRevealed:bool = self.board.getCell(toReveal).revealed
        isGuess:bool = self.board.isGuess(toReveal)

        # take action and get reward
        reward:float = self.board.reveal(*toReveal)

        # get encoding
        encoding:np.ndarray = self.board.getEncoding()

        # finished flags
        truncated:bool = False
        terminated:bool = self.board.isFinished()

        self.num_revealed += int(alreadyRevealed)
        self.num_guesses += int(isGuess)

        # update info dict
        info:dict[str, Any] = {
            "won" : self.board.isWon(),
            "choseRevealed" : alreadyRevealed,
            "isguess" : isGuess,
            "num_revealed": self.num_revealed,
            "num_guesses": self.num_guesses
        }

        return encoding, reward, terminated, truncated, info

    def reset(self, *, seed:int | None = None, options:dict[str, Any] | None = None) -> tuple[np.ndarray, dict[str, Any]]:
        """
        - called at the start of each episode
        - if seed, creates a new board and shuffles according to that seed
        - if seed is None, creates a new random board layout
        - reveals longest cascade, to reduce initial guessing.
        """
        super().reset(seed=seed)

        # create new board
        self.board.seed = seed
        self.board.reset()
        self.board.revealLongestCascade()
        self.num_guesses = 0
        self.num_revealed = 0

        return self.board.getEncoding(), {}


