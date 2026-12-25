from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "secret_mansion_game_key"

rooms = {
    "library": {
        "name": "The Library",
        "description": "An old library filled with dusty books and mysterious papers.",
        "clue": "A mysterious note says: The truth is hidden beneath the house.",
        "item": "Mysterious Note"
    },

    "bedroom": {
        "name": "The Bedroom",
        "description": "A dark bedroom with an old wardrobe and broken mirror.",
        "clue": "You discover a small silver key under the bed.",
        "item": "Silver Key"
    },

    "kitchen": {
        "name": "The Kitchen",
        "description": "An abandoned kitchen with an old family photograph.",
        "clue": "The photograph reveals a secret basement door.",
        "item": "Old Photograph"
    },

    "basement": {
        "name": "The Basement",
        "description": "A hidden basement containing an old locked diary.",
        "clue": "The diary reveals the mansion's hidden secret.",
        "item": "Secret Diary"
    }
}


@app.route("/")
def home():
    session.clear()

    session["detective"] = ""
    session["visited"] = []
    session["inventory"] = []
    session["game_over"] = False

    return render_template("index.html", page="home")


@app.route("/start", methods=["POST"])
def start():
    detective = request.form.get("detective", "").strip()

    if not detective:
        return redirect(url_for("home"))

    session["detective"] = detective

    return redirect(url_for("game"))


@app.route("/game")
def game():
    if "detective" not in session or not session["detective"]:
        return redirect(url_for("home"))

    return render_template(
        "index.html",
        page="game",
        detective=session["detective"],
        rooms=rooms,
        visited=session["visited"],
        inventory=session["inventory"]
    )


@app.route("/explore/<room_name>")
def explore(room_name):

    if room_name not in rooms:
        return redirect(url_for("game"))

    if "detective" not in session:
        return redirect(url_for("home"))

    if room_name == "basement" and "Silver Key" not in session["inventory"]:
        return render_template(
            "index.html",
            page="locked",
            message="The basement is locked! Find the Silver Key first."
        )

    room = rooms[room_name]

    if room_name not in session["visited"]:
        session["visited"].append(room_name)
        session["inventory"].append(room["item"])

    return render_template(
        "index.html",
        page="room",
        room=room,
        room_name=room_name,
        detective=session["detective"],
        inventory=session["inventory"],
        visited=session["visited"]
    )


@app.route("/investigate")
def investigate():

    if len(session.get("visited", [])) < 4:
        return redirect(url_for("game"))

    return render_template(
        "index.html",
        page="investigate",
        detective=session["detective"],
        inventory=session["inventory"]
    )


@app.route("/solve", methods=["POST"])
def solve():

    answer = request.form.get("answer", "").strip().lower()

    if len(session.get("visited", [])) < 4:
        return redirect(url_for("game"))

    if answer == "basement":
        session["game_over"] = True

        return render_template(
            "index.html",
            page="success",
            detective=session["detective"],
            message="Congratulations! You solved the Secret Mansion Mystery!",
            inventory=session["inventory"]
        )

    return render_template(
        "index.html",
        page="wrong",
        message="Incorrect answer! Investigate the clues carefully and try again."
    )


@app.route("/restart")
def restart():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
