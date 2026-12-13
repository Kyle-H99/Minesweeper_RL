import numpy as np
from .Cell import Cell
from .SafeCell import SafeCell
from .BombCell import BombCell
from .CellType import CellType
from .CellFactory import CellFactory

class MinesweeperBoard:
    """
    - 2 ways to create - randomly or from a given 2d grid
    """

    def __init__(self) -> None:

        self.rows: int
        self.cols:int
        self.bombs:int
        self.seed:int | None

        # the board objects, all arrays hold Cells
        self.bombArray:list[BombCell]
        self.safeCellsArray:list[SafeCell]
        self.theBoard: list[list[Cell]]

        # properties for gameplay
        self.remainingSafeCells:int


# creation methods

    def makeGridRandom(self, rows:int, cols:int, bombs: int, seed:int | None) -> None:
        """
        - sets all self properties
        """
        bombArray: np.ndarray = np.array([CellFactory.make(CellType.BOMB) for _ in range(bombs)])
        safeCellsArray: np.ndarray = np.array([CellFactory.make(CellType.SAFE) for _ in range((rows*cols)-bombs)])
        flatGrid: np.ndarray = np.concatenate([bombArray, safeCellsArray])

        rng = np.random.default_rng(seed=seed)
        rng.shuffle(flatGrid)

        grid2D:np.ndarray = flatGrid.reshape(rows, cols)

        self._assignCellCoordinates(grid2D)
        self._assignProperties(rows, cols, seed, bombArray, safeCellsArray, grid2D)
        self._assignNumbersToCells()

    def makeGridFromSpecification(self, spec:list[list[str]]) -> None:

        grid2D:np.ndarray = np.empty(np.shape(spec), dtype=object)
        bombArray:list[Cell] = []
        safeCellsArray:list[Cell] = []

        # fill grid
        for row in range(grid2D.shape[0]):
            for col in range(grid2D.shape[1]):

                if spec[row][col] == "B":
                    cell:Cell = CellFactory.make(CellType.BOMB)
                    grid2D[row][col] = cell
                    bombArray.append(cell)
                else:
                    cell:Cell = CellFactory.make(CellType.SAFE)
                    safeCellsArray.append(cell)
                    grid2D[row][col] = cell

        
        self._assignCellCoordinates(grid2D)
        self._assignProperties(grid2D.shape[0], grid2D.shape[1], None, np.array(bombArray), np.array(safeCellsArray), grid2D)
        self._assignNumbersToCells()

    def _calcAdjacentBombs(self, cell:SafeCell) -> None:
        """
        - calculates a cell's number based on its neighbors
        - updates the cell object
        """

        neighbors:list[Cell] = self.getNeighborCells(cell)

        cell.adjacentBombs = sum(isinstance(neighbor, BombCell) for neighbor in neighbors)

    def _assignNumbersToCells(self) -> None:
        """
        calculates each cell's adjacent bombs
        """
        cell:SafeCell
        for cell in self.safeCellsArray:
            self._calcAdjacentBombs(cell)

    def _assignProperties(self, rows:int, cols:int, seed:int | None, bombArray: np.ndarray, safeCells:np.ndarray, theBoard:np.ndarray) -> None:

        # set all properties
        self.rows = rows
        self.cols = cols
        self.seed = seed

        self.bombArray = bombArray.tolist()
        self.safeCellsArray = safeCells.tolist()
        self.theBoard = theBoard.tolist()
        self.remainingSafeCells = len(self.safeCellsArray)
        self.bombs = len(self.bombArray)
    
    def _assignCellCoordinates(self, grid2D: np.ndarray) -> None:

        for i, cell in enumerate(grid2D.flatten()):
            cell.setCoords(*divmod(i, grid2D.shape[1]))


# getters
    # a lot of these can be private
    
    def isFinished(self) -> bool:
        """
        True if any bomb is revealed, or all safe cells are revealed
        False otherwise
        """
        return self.isWon() or self.isLost()

    def isWon(self) -> bool:

        safeCellsCleared:bool = all(cell.revealed for cell in self.safeCellsArray)

        return safeCellsCleared and not self.isLost()

    def isLost(self) -> bool:
        return any(cell.revealed for cell in self.bombArray)

        
    def getNeighborCells(self, cell:Cell) -> list[Cell]:
        """
        - returns a list of cell objects that neighbor a cell
        - handles OOB cases
        - used for cascading and calculating cell number
        """

        # calc offsets
        offsets: np.ndarray = np.array([[i,j] for i in range(-1,2) for j in range(-1,2) if [i,j] != [0,0]])

        # add them to our cell's coords to get neighbor coords
        neighborCoords: np.ndarray = np.array([cell.row, cell.col]) + offsets

        # create a mask for coords in range, filter out rest
        rows = neighborCoords[:,0]
        cols = neighborCoords[:,1]

        coordsInRange: np.ndarray = (rows >= 0) & (rows < self.rows) & (cols >= 0) & (cols < self.cols)
        filteredCoords:np.ndarray = neighborCoords[coordsInRange]

        neighbors:list[Cell] = [self.theBoard[r][c] for r, c in filteredCoords]

        return neighbors

    def getCurrentBoard(self, trueVals:bool) -> list[list[int]]:
        """
        - returns the 2d representation of the board
        - called by encode()
        - unknown == -1, bomb == 10, 0-8 equal that many adjacent
        """

        return [[cell.getCurrentVal() for cell in row] for row in self.theBoard]

    def getTrueBoard(self) -> list[list[str]]:
        raise NotImplementedError
        """
        - Returns board with true values
        - used for testing; make sure board is being generated properly
        """
        return [[cell.getTrueVal() for cell in row] for row in self.theBoard] 
    
    def prettyPrintBoard(self, trueVals:bool) -> None:

        print()
        for row in range(self.rows):
            for col in range(self.cols):
                cell:Cell = self.theBoard[row][col]
                val = cell.getTrueVal() if trueVals else cell.getCurrentVal()
                print(f"{val:>3}", end=" ")
            print()

    def getLongestCascade(self) -> list[SafeCell]:
        """
        - finds a longest cascade, doesn't break ties
        - used for first turn so as to reduce initial guessing
        - if no cascade exists, i.e. no 0 cells, list is empty
        """
        longestCascade: list[SafeCell] = []

        cell:SafeCell
        for cell in self.safeCellsArray:
            if cell.adjacentBombs == 0:
                cells: list[SafeCell] = self._cascade(cell, reveal=False)
                if len(cells) > len(longestCascade):
                    longestCascade = cells

        return longestCascade

    def getEncoding(self) -> np.ndarray:
        """
        - encodes the grid to a 10 x Rows x Cols array
        - input into the CNN
        - 10 layers of 2d grids, each layer represents a one-hot encoding for cells of that value
        - layer 10 (value 9) represents cells that are hidden, which are coded as -1 before encoding
        - bombs do not have their own layer
        - **Note to self**: for what its worth, claude gave me a super convoluted method for filling out the one-hot encodings, not intuitive at all. spent 10 minutes trying to figure out what was going on. My way is much better. AI is trash
        """
        """
        claude's proposed answer (i was encoding bombs as -1 at the time)

        board = np.where(board == -1, 9, board) # recode -1 to 9
        eye: np.ndarray = np.eye(10, dtype=np.float32)[board]
        eye = np.moveaxis(eye, -1, 0)
        """

        board: np.ndarray = np.array(self.getCurrentBoard(trueVals=False))

        # fill in one-hot encodings
        encoding:np.ndarray = np.zeros((10, self.rows, self.cols), dtype=np.float32)
        for i in range(10):
            encoding[i] = (board == i)

        return encoding

    def getBoardDimensions(self) -> tuple[int, int]:
        return (self.rows, self.cols)



# setters

    def reveal(self, row:int, col:int) -> int:
        """
        - if cell is already revealed, return -1 as a punishment 
        - handles non-cascades separately from cascades
        - takes a coordinate and reveals the cell
        - decrements remaining cells
        - returns reward for clearing cell, hitting mine, or total if cascade
        """

        theCell:Cell = self.theBoard[row][col]

        if theCell.revealed:
            return -1

        if isinstance(theCell, BombCell):
            theCell.revealCell()
            self.remainingSafeCells -= 1
            return theCell.reward

        assert(isinstance(theCell, SafeCell))

        if theCell.adjacentBombs > 0:
            theCell.revealCell()
            self.remainingSafeCells -= 1
            return theCell.reward

        # cascade
        cascade:list[SafeCell] = self._cascade(theCell, reveal=True)
        self.remainingSafeCells -= len(cascade)            
        thisReward = sum([cell.reward for cell in cascade])
            

        return thisReward

    def _cascade(self, cell:Cell, reveal:bool) -> list[SafeCell]:
        """
        - called on a cell when its number == 0
        - if reveal is True, will reveal the cells
        - returns the list of cells in the cascade
        """
        
        cells: list[SafeCell] = self._cascadeHelper(cell, reveal)

        # reset visits
        for cell in self.safeCellsArray:
            cell.visited = False

        return cells

    def _cascadeHelper(self, cell:Cell, reveal:bool) -> list[SafeCell]:
        """
        - purpose is to reveal all cells part of a cascade with adj bombs == 0

        base cases
            - bombs always return []
            - Now, we know we must be a safe cell. Either we are the first cell called with adjbombs = 0, or a safe cell with adjbombs > 0 from a recursive call
            - if adjBombs > 0, this recursive branch is over. return []
        recursive case: 
            - mark cell as visited
            - get a list of all upstream cells
            - add this cell to it and return list
        """
        if isinstance(cell, BombCell):
            return []
        
        assert(isinstance(cell, SafeCell))

        if cell.visited or cell.adjacentBombs > 0: # this branch is done. no more upstream cells to collect
            return []

        # now we know this cell is part of a cascade
        # get all cells upstream in the cascade
        # then add this cell to the cascade and return
        thisCascade: list[SafeCell] = []
        cell.visited = True

        for neighbor in self.getNeighborCells(cell):
            thisCascade.extend(self._cascadeHelper(neighbor, reveal))

        if reveal:
            cell.revealCell()

        thisCascade.append(cell)

        return thisCascade

