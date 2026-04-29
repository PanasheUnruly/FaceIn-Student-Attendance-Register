from pymongo import MongoClient
from datetime import datetime

client = MongoClient("mongodb+srv://schooladmin:Admin#2025@schooladmin.aivll1q.mongodb.net/?appName=schooladmin")

db = client["attendance_system"]
collection = db["records"]

# =========================
# ✅ FIXED ATTENDANCE INSERT
# =========================
import pickle

def mark_attendance(name):

    try:
        with open("student_classes.pkl", "rb") as f:
            student_classes = pickle.load(f)
    except:
        student_classes = {}

    class_name = student_classes.get(name, "Unknown")

    data = {
        "name": name,
        "class": class_name,
        "status": "PRESENT",
        "day": datetime.now().strftime("%A"),
        "time": datetime.now().strftime("%H:%M:%S")
    }

    collection.insert_one(data)