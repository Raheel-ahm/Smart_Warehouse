from pymongo import MongoClient
import json

try:
    client = MongoClient("mongodb://localhost:27017/")
    db = client['warehouse_db']
    robots = list(db.robots.find({}, {'_id': 0, 'id': 1, 'x': 1, 'y': 1, 'battery': 1, 'status': 1}))
    tasks = list(db.tasks.find({}, {'_id': 0, 'id': 1, 'x': 1, 'y': 1, 'priority': 1, 'weight': 1}))

    print(f"Robots Data: {json.dumps(robots, indent=2)}")
    print(f"Tasks Data: {json.dumps(tasks, indent=2)}")
    
except Exception as e:
    print(f"Error: {e}")
