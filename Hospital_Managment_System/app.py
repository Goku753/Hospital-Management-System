from flask import Flask, render_template, request, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "hospital_secret_key"

# ---------- DATABASE SETUP ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")


def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    con = db()
    c = con.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        password TEXT,
        role TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS doctors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        department TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient TEXT,
        doctor TEXT,
        date TEXT,
        symptoms TEXT,
        status TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS prescriptions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient TEXT,
        doctor TEXT,
        diagnosis TEXT,
        medicine TEXT,
        date TEXT
    )
    """)

    con.commit()
    con.close()


# ---------- AUTH ----------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        con = db()
        user = con.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        ).fetchone()

        if user:
            session["name"] = user["name"]
            session["role"] = user["role"]

            if user["role"] == "admin":
                return redirect("/admin")
            elif user["role"] == "doctor":
                return redirect("/doctor")
            else:
                return redirect("/patient")

        return "Invalid Login"

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]

        con = db()
        con.execute(
            "INSERT INTO users (name,email,password,role) VALUES (?,?,?,?)",
            (name, email, password, role)
        )
        con.commit()
        con.close()

        return redirect("/")

    return render_template("register.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------- PATIENT ----------
@app.route("/patient")
def patient():
    if "role" not in session or session["role"] != "patient":
        return redirect("/")

    con = db()
    doctors = con.execute("SELECT name FROM doctors").fetchall()
    records = con.execute(
        "SELECT * FROM prescriptions WHERE patient=?",
        (session["name"],)
    ).fetchall()

    return render_template(
        "patient.html",
        doctors=doctors,
        records=records
    )


@app.route("/book", methods=["POST"])
def book():
    doctor = request.form.get("doctor")
    date = request.form.get("date")
    symptoms = request.form.get("symptoms")

    if not doctor or not date or not symptoms:
        return "Missing data"

    con = db()
    con.execute(
        "INSERT INTO appointments (patient,doctor,date,symptoms,status) VALUES (?,?,?,?,?)",
        (session["name"], doctor, date, symptoms, "Pending")
    )
    con.commit()
    con.close()

    return "Appointment Booked!"


# ---------- DOCTOR ----------
@app.route("/doctor")
def doctor():
    if "role" not in session or session["role"] != "doctor":
        return redirect("/")

    con = db()
    appointments = con.execute(
        "SELECT * FROM appointments WHERE doctor=?",
        (session["name"],)
    ).fetchall()

    return render_template("doctor.html", appointments=appointments)


@app.route("/prescribe", methods=["POST"])
def prescribe():
    patient = request.form["patient"]
    doctor = request.form["doctor"]
    diagnosis = request.form["diagnosis"]
    medicine = request.form["medicine"]

    con = db()
    con.execute(
        "INSERT INTO prescriptions (patient,doctor,diagnosis,medicine,date) VALUES (?,?,?,?,date('now'))",
        (patient, doctor, diagnosis, medicine)
    )
    con.commit()
    con.close()

    return "Prescription Saved!"


# ---------- ADMIN ----------
@app.route("/admin")
def admin():
    if "role" not in session or session["role"] != "admin":
        return redirect("/")
    return render_template("admin.html")


@app.route("/admin/doctors")
def admin_doctors():
    con = db()
    doctors = con.execute("SELECT * FROM doctors").fetchall()
    return render_template("admin_doctors.html", doctors=doctors)


@app.route("/admin/patients")
def admin_patients():
    con = db()
    patients = con.execute(
        "SELECT name,email FROM users WHERE role='patient'"
    ).fetchall()
    return render_template("admin_patients.html", patients=patients)


@app.route("/admin/appointments")
def admin_appointments():
    con = db()
    appointments = con.execute("SELECT * FROM appointments").fetchall()
    return render_template("admin_appointments.html", appointments=appointments)


@app.route("/admin/ai-reports")
def admin_ai():
    con = db()
    data = con.execute(
        "SELECT doctor, COUNT(*) as total FROM appointments GROUP BY doctor"
    ).fetchall()
    return render_template("admin_ai.html", data=data)


# ---------- RUN ----------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
