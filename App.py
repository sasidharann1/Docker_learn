
from flask import Flask, request, jsonify
import sys

app = Flask(__name__)

LINES = [
    (0,1,2), (3,4,5), (6,7,8),
    (0,3,6), (1,4,7), (2,5,8),
    (0,4,8), (2,4,6)
]


def find_winner(board):
    for a, b, c in LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]

    if all(board):
        return "draw"

    return None


@app.route("/")
def home():
    version = f"{sys.version_info.major}.{sys.version_info.minor}"
    return PAGE.replace("PY_VERSION", version)


@app.route("/check", methods=["POST"])
def check():
    data = request.get_json(silent=True)

    if not data or not isinstance(data.get("board"), list):
        return jsonify({"error": "Invalid board"}), 400

    board = data["board"]

    if len(board) != 9 or any(v not in ("", "X", "O") for v in board):
        return jsonify({"error": "Invalid board"}), 400

    result = find_winner(board)

    if result in ("X", "O"):
        message = f"{result} wins! 🎉"
    elif result == "draw":
        message = "It's a draw!"
    else:
        message = None

    return jsonify({
        "done": result is not None,
        "message": message
    })


PAGE = """
<!DOCTYPE html>
<html>
<head>
<title>XO Game</title>

<style>
body {
    font-family: sans-serif;
    background: #111;
    color: #fff;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding-top: 40px;
}

#board {
    display: grid;
    grid-template-columns: repeat(3, 100px);
    gap: 8px;
    margin: 20px;
}

.cell {
    width: 100px;
    height: 100px;
    background: #222;
    border-radius: 12px;
    font-size: 48px;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
}

.cell:hover {
    background: #333;
}

button {
    padding: 10px 24px;
    font-size: 16px;
    border: none;
    border-radius: 8px;
    cursor: pointer;
}

small {
    color: #888;
    margin-top: 20px;
}
</style>
</head>

<body>

<h1>XO Game</h1>
<h2 id="status">X's turn</h2>

<div id="board"></div>

<button onclick="reset()">Restart</button>

<small>Running on Python PY_VERSION</small>

<script>

let board, turn, over, busy;

const boardEl = document.getElementById("board");
const statusEl = document.getElementById("status");

function reset() {
    board = Array(9).fill("");
    turn = "X";
    over = false;
    busy = false;

    statusEl.textContent = "X's turn";

    draw();
}

function draw() {
    boardEl.innerHTML = "";

    board.forEach((v, i) => {
        const cell = document.createElement("div");

        cell.className = "cell";
        cell.textContent = v;
        cell.onclick = () => play(i);

        boardEl.appendChild(cell);
    });
}

async function play(i) {
    if (over || busy || board[i]) return;

    busy = true;

    board[i] = turn;
    draw();

    try {
        const res = await fetch("/check", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ board })
        });

        if (!res.ok) {
            throw new Error("Server error");
        }

        const data = await res.json();

        if (data.done) {
            over = true;
            statusEl.textContent = data.message;
        } else {
            turn = turn === "X" ? "O" : "X";
            statusEl.textContent = turn + "'s turn";
        }

    } catch (error) {
        board[i] = "";
        draw();
        statusEl.textContent = "Connection error. Try again.";
    } finally {
        busy = false;
    }
}

reset();

</script>

</body>
</html>
"""


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)

