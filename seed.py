from db import collection
from datetime import datetime

collection.delete_many({})  # optional reset (REMOVE if you want to keep real data)

fake_data = [
    {"name": "Panashe", "status": "PRESENT", "time": "08:00:01", "day": "Monday", "date": "2026-04-22"},
    {"name": "Tendai", "status": "PRESENT", "time": "08:05:10", "day": "Monday", "date": "2026-04-22"},
    {"name": "Ruth", "status": "PRESENT", "time": "08:02:45", "day": "Tuesday", "date": "2026-04-23"},
    {"name": "Kudzai", "status": "PRESENT", "time": "08:10:22", "day": "Tuesday", "date": "2026-04-23"},
    {"name": "Panashe", "status": "PRESENT", "time": "08:01:12", "day": "Wednesday", "date": "2026-04-24"},
    {"name": "Tendai", "status": "PRESENT", "time": "08:03:44", "day": "Thursday", "date": "2026-04-25"},
    {"name": "Ruth", "status": "PRESENT", "time": "08:07:33", "day": "Friday", "date": "2026-04-26"},
]

collection.insert_many(fake_data)

print("✅ Fake attendance data inserted")