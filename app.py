
from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
from datetime import datetime
from google import genai

app = Flask(__name__)


def init_db():
    conn = sqlite3.connect("travelmate.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS trips (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            destination TEXT NOT NULL,
            start_date TEXT,
            end_date TEXT,
            budget REAL,
            notes TEXT
        )
    """)

    conn.commit()
    conn.close()


init_db()


# Connect to database
def get_db():
    conn = sqlite3.connect("travelmate.db")
    conn.row_factory = sqlite3.Row
    return conn

# Create database table
def create_table():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS trips (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            destination TEXT NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            budget REAL NOT NULL,
            notes TEXT
        )
    """)

    conn.commit()
    conn.close()

# Home page
@app.route("/")
def home():
    conn = get_db()
    trips = conn.execute(
        "SELECT * FROM trips ORDER BY id DESC"
    ).fetchall()
    conn.close()

    return render_template("index.html", trips=trips)

# Add a new trip
@app.route("/add", methods=["POST"])
def add_trip():
    destination = request.form["destination"].strip()
    start_date = request.form["start_date"]
    end_date = request.form["end_date"]
    budget = request.form["budget"]
    notes = request.form.get("notes", "")

    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        budget = float(budget)

        if not destination or end < start or budget <= 0:
            return "Please enter valid trip details.", 400

    except ValueError:
        return "Invalid date or budget.", 400

    conn = get_db()

    conn.execute("""
        INSERT INTO trips
        (destination, start_date, end_date, budget, notes)
        VALUES (?, ?, ?, ?, ?)
    """, (destination, start_date, end_date, budget, notes))

    conn.commit()
    conn.close()

    return redirect(url_for("home"))

# Delete a trip
@app.route("/delete/<int:trip_id>")
def delete_trip(trip_id):
    conn = get_db()

    conn.execute(
        "DELETE FROM trips WHERE id = ?", (trip_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("home"))

@app.route("/generate-itinerary", methods=["POST"])
def generate_itinerary():
    try:
        data = request.get_json()

        destination = data.get("destination", "").strip()
        days = int(data.get("days", 3))
        budget = data.get("budget", "Not specified")

        if not destination:
            return jsonify({"error": "Enter a destination."}), 400

        if days < 1 or days > 14:
            return jsonify({"error": "Choose between 1 and 14 days."}), 400

        client = genai.Client()

        prompt = f"""
        Create a travel itinerary for {destination}.
        Duration: {days} days.
        Budget: {budget}.

        Include:
        1. A day-by-day travel plan.
        2. Popular attractions.
        3. Food suggestions.
        4. Travel tips.
        5. An estimated budget breakdown.

        Use plain text only.
        Do not use Markdown symbols such as **, ###, or *.
        Use clear headings and numbered lists.
        Put each activity on a separate line.
        Make the plan practical and beginner-friendly.
        Mention that prices and opening hours should be verified.
        """

        response = client.interactions.create(
            model="gemini-3.8-flash",
            input=prompt
        )

        return jsonify({"itinerary": response.output_text})

    except Exception as e:
        print("Gemini error:", e)
        return jsonify({
            "error": "Could not generate itinerary. Please try again."
        }), 500

if __name__ == "__main__":
    create_table()
    app.run(debug=True)
