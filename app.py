from flask import Flask, render_template, request, redirect, session, jsonify
from db import collection
import os
from datetime import datetime
import base64
import json
import subprocess
from PIL import Image
from io import BytesIO
import pickle

app = Flask(__name__)
app.secret_key = "attendance_secret_key"

# Allow larger uploads (camera images)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024


# =========================
# 🟡 SIMULATED DATA (PAST DAYS)
# =========================
SIMULATED_DATA = {
    "Monday": [
        {"name": "Panashe", "time": "08:01", "status": "PRESENT"},
        {"name": "Tendai", "time": "08:05", "status": "PRESENT"},
    ],
    "Tuesday": [
        {"name": "Ruth", "time": "08:10", "status": "PRESENT"},
        {"name": "Blessing", "time": "08:12", "status": "PRESENT"},
    ],
    "Wednesday": [
        {"name": "Tendai", "time": "08:02", "status": "PRESENT"},
    ],
    "Thursday": [
        {"name": "Panashe", "time": "08:00", "status": "PRESENT"},
        {"name": "Ruth", "time": "08:04", "status": "PRESENT"},
    ],
    "Friday": [
        {"name": "Blessing", "time": "08:03", "status": "PRESENT"},
    ]
}


# =========================
# 🧾 ENROLL STUDENT (FIXED)
# =========================
@app.route("/enroll", methods=["POST"])
def enroll():

    name = request.form.get("name")
    surname = request.form.get("surname")
    class_name = request.form.get("class_name")

    if not name or not surname:
        return "Missing student details"

    full_name = f"{name}_{surname}"
    dataset_path = os.path.join("dataset", full_name)
    os.makedirs(dataset_path, exist_ok=True)

    saved_count = 0

    # =========================
    # 📷 CAMERA IMAGE
    # =========================
    img_data = request.form.get("captured_images")

    if img_data:
        try:
            header, encoded = img_data.split(",", 1)
            img_bytes = base64.b64decode(encoded)
            image = Image.open(BytesIO(img_bytes))

            path = os.path.join(dataset_path, f"capture_{saved_count}.jpg")
            image.save(path)
            saved_count += 1

        except Exception as e:
            print("Camera image error:", e)

    # =========================
    # 📁 UPLOADED IMAGES
    # =========================
    files = request.files.getlist("images")

    for file in files:
        if file and file.filename != "":
            path = os.path.join(dataset_path, f"upload_{saved_count}.jpg")
            file.save(path)
            saved_count += 1

    # 🚨 NO IMAGES = STOP
    if saved_count == 0:
        return "No images provided (upload or capture required)"

    # =========================
    # 🧠 SAVE CLASS MAPPING
    # =========================
    try:
        with open("student_classes.pkl", "rb") as f:
            student_classes = pickle.load(f)
    except:
        student_classes = {}

    student_classes[f"{name} {surname}"] = class_name

    with open("student_classes.pkl", "wb") as f:
        pickle.dump(student_classes, f)

    print(f"✅ Saved {full_name} with {saved_count} images")

    # =========================
    # 🔄 AUTO TRAIN MODEL
    # =========================
    print("🔄 Training model...")
    subprocess.run(["python", "train_model.py"])

    return redirect("/teacher")


# =========================
# 🏠 HOME
# =========================
@app.route("/")
def home():
    return render_template("index.html")


# =========================
# 🔐 LOGIN
# =========================
@app.route("/login/teacher", methods=["GET", "POST"])
def teacher_login():
    if request.method == "POST":
        if request.form["username"] == "teacher" and request.form["password"] == "123":
            session["role"] = "teacher"
            return redirect("/teacher")
    return render_template("login_teacher.html")


@app.route("/login/headmaster", methods=["GET", "POST"])
def headmaster_login():
    if request.method == "POST":
        if request.form["username"] == "admin" and request.form["password"] == "123":
            session["role"] = "headmaster"
            return redirect("/headmaster")
    return render_template("login_headmaster.html")


# =========================
# 🚪 LOGOUT
# =========================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# =========================
# 📡 LIVE DATA API
# =========================
@app.route("/live-data")
def live_data():
    records = list(collection.find().sort("_id", -1).limit(20))
    for r in records:
        r["_id"] = str(r["_id"])
    return {"data": records}


# =========================
# 👨‍🏫 TEACHER DASHBOARD
# =========================
@app.route("/teacher")
def teacher_dashboard():

    selected_day = request.args.get("day", datetime.now().strftime("%A"))

    today = datetime.now().strftime("%A")
    days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

    students = []
    seen = set()

    # FUTURE → EMPTY
    if days_order.index(selected_day) > days_order.index(today):
        students = []

    # TODAY → REAL DATA
    elif selected_day == today:
        records = collection.find({
            "day": selected_day,
            "status": "PRESENT"
        })

        for r in records:
            name = r.get("name")

            if name in seen:
                continue

            seen.add(name)

            students.append({
                "name": name,
                "time": r.get("time"),
                "status": r.get("status")
            })

    # PAST → SIMULATED
    else:
        simulated = SIMULATED_DATA.get(selected_day, [])

        for s in simulated:
            if s["name"] in seen:
                continue

            seen.add(s["name"])
            students.append(s)

    return render_template(
        "teacher.html",
        students=students,
        selected_day=selected_day
    )


# =========================
# 👨‍💼 HEADMASTER DASHBOARD
# =========================
@app.route("/headmaster")
def headmaster_dashboard():

    selected_range = request.args.get("range", "Today")

    # =========================
    # 🟡 YESTERDAY (SIMULATED)
    # =========================
    if selected_range == "Yesterday":

        total = 180
        present = 165
        absent = 10
        late = 5
        attendance_rate = round((present / total) * 100, 1)

        class_data = [
            {"class":"Grade 10-B","total":32,"present":29,"absent":2,"late":1,"percent":90.6,"trend":"up"},
            {"class":"Grade 9-A","total":28,"present":25,"absent":2,"late":1,"percent":89.3,"trend":"down"},
        ]

    # =========================
    # 🔴 TODAY (REAL)
    # =========================
    else:

        today = datetime.now().strftime("%A")

        records = list(collection.find({
            "day": today,
            "status": "PRESENT"
        }))

        # REMOVE DUPLICATES
        unique = {}
        for r in records:
            name = r.get("name")
            if name not in unique:
                unique[name] = r

        records = list(unique.values())

        present = len(records)
        total = present
        absent = 0
        late = 0

        attendance_rate = round((present / total) * 100, 1) if total else 0

        class_data = []

        for r in records:
            cls = r.get("class", "Unknown")

            class_data.append({
                "class": cls,
                "total": 1,
                "present": 1,
                "absent": 0,
                "late": 0,
                "percent": 100,
                "trend": "up"
            })

    low_classes = sorted(class_data, key=lambda x: x["percent"])[:2]
    top_classes = sorted(class_data, key=lambda x: x["percent"], reverse=True)[:2]

    return render_template(
        "headmaster.html",
        total=total,
        present=present,
        absent=absent,
        late=late,
        attendance_rate=attendance_rate,
        class_data=class_data,
        low_classes=low_classes,
        top_classes=top_classes,
        selected_range=selected_range
    )


if __name__ == "__main__":
    app.run(debug=True)