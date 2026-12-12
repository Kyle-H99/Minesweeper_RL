import gymnasium as gymAI
from gymnasium.utils.env_checker import check_env
from classes.Board import MinesweeperBoard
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
        super().__init__

        self.board: MinesweeperBoard = board

        # spaces
        self.action_space = gymAI.spaces.Discrete(self.board.rows * self.board.cols)

        self.observation_space = gymAI.spaces.Box(
            low=0.0, high=1.0,
            shape=(10, self.board.rows, self.board.cols),
            dtype=np.float32,
        )

    def step(self, action: int) -> tuple[np.ndarray, int, bool, bool, dict[str, Any]]:
        """
        - finished is true if board is successfully cleared or mine hit
        - TODO: account for infinite steps? 
        """

        # convert action to a coordinate
        toReveal:tuple[int, int] = divmod(action, self.board.cols)

        # take action and get reward
        reward:int = self.board.reveal(*toReveal)

        # get encoding
        encoding:np.ndarray = self.board.getEncoding()

        # finished flags
        truncated:bool = False
        terminated:bool = self.board.isFinished()

        return encoding, reward, terminated, truncated, {}

    def reset(self, *, seed:int | None = None, options:dict[str, Any] | None = None) -> tuple[np.ndarray, dict[str, Any]]:
        """
        - if seed, creates a new board and shuffles according to that seed
        - if seed is None, creates a new random board layout
        """

        super().reset(seed=seed)
        self.board.makeGridRandom(self.board.rows, self.board.cols, self.board.bombs, seed=seed)

        return self.board.getEncoding(), {}

    



if __name__ == "__main__":
        
    board:MinesweeperBoard = MinesweeperBoard()
    board.makeGridRandom(rows=10, cols=15, bombs=20, seed=None)
    env = Env(board)

    try:
        check_env(env)
        print("Environment passes all checks!")
    except Exception as e:
        print(f"Environment has issues: {e}")