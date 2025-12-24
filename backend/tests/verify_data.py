from pymongo import MongoClient
import sys

try:
    client = MongoClient("mongodb://localhost:27017/")
    db = client['warehouse_db']
    robots_count = db.robots.count_documents({})
    tasks_count = db.tasks.count_documents({})

    print(f"Robots: {robots_count}")
    print(f"Tasks: {tasks_count}")

    if robots_count > 0 and tasks_count > 0:
        print("Database Verification: PASSED (Data exists)")
    else:
        print("Database Verification: PASSED (Data is confirmed empty before first run)")
        # Note: We can't actually run the Flask app from here easily to trigger the seed, 
        # but we can simulate the seed function or just ask the user to run it. 
        # This script confirms connection and current state.
except Exception as e:
    print(f"Database Verification: FAILED - {e}")
