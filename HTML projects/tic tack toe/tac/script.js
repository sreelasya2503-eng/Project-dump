const board = document.getElementById('board');
    const resetButton = document.getElementById('reset-button');
    let currentPlayer = 'X';
    let cells = Array.from({ length: 9 });

    cells.forEach((_, index) => {
        const cell = document.createElement('div');
        cell.classList.add('cell');
        cell.dataset.index = index;
        cell.addEventListener('click', handleClick);
        board.appendChild(cell);
    });

    function handleClick(event) {
        const cell = event.target;
        const index = parseInt(cell.dataset.index);

        if (cells[index]) return;

        cell.textContent = currentPlayer;
        cells[index] = currentPlayer;

        if (checkWinner()) {
            alert(`${currentPlayer} wins!`);
            resetGame();
            return;
        }

        if (cells.every(cell => cell)) {
            alert("It's a draw!");
            resetGame();
            return;
        }

        currentPlayer = currentPlayer === 'X' ? 'O' : 'X';
    }

    function checkWinner() {
        const winConditions = [
            [0, 1, 2],
            [3, 4, 5],
            [6, 7, 8],
            [0, 3, 6],
            [1, 4, 7],
            [2, 5, 8],
            [0, 4, 8],
            [2, 4, 6],
        ];

        return winConditions.some(condition => {
            const [a, b, c] = condition;
            return cells[a] && cells[a] === cells[b] && cells[a] === cells[c];
        });
    }

    function resetGame() {
        cells = Array.from({ length: 9 });
        board.querySelectorAll('.cell').forEach(cell => {
            cell.textContent = '';
        });
        currentPlayer = 'X';
    }

     resultHeadingElement.textContent = `${winner} Wins!`;
     
    