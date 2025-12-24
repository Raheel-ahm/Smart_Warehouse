from pymongo import MongoClient
from bson.objectid import ObjectId
from typing import List, Dict, Any, Optional

class MongoDBManager:
    def __init__(self, connection_string: str = "mongodb://localhost:27017/", db_name: str = "warehouse_db"):
        self.client = MongoClient(connection_string)
        self.db = self.client[db_name]
        self.robots_collection = self.db['robots']
        self.tasks_collection = self.db['tasks']

    # --- Robots CRUD ---

    def get_robots(self) -> List[Dict[str, Any]]:
        """Retrieve all robots from the database."""
        robots = list(self.robots_collection.find())
        for robot in robots:
            robot['_id'] = str(robot['_id'])
        return robots

    def add_robot(self, robot_data: Dict[str, Any]) -> str:
        """Add a new robot to the database."""
        # Ensure default fields
        defaults = {
            'x': 0, 'y': 0, 
            'battery': 100, 
            'maxLoad': 50, 
            'status': 'idle',
            'assigned_task': None
        }
        for key, value in defaults.items():
            if key not in robot_data:
                robot_data[key] = value
        
        result = self.robots_collection.insert_one(robot_data)
        return str(result.inserted_id)

    def update_robot(self, robot_id: str, update_data: Dict[str, Any]) -> bool:
        """Update an existing robot."""
        # Prevent updating _id
        if '_id' in update_data:
            del update_data['_id']
            
        result = self.robots_collection.update_one(
            {'id': robot_id},  # Assuming 'id' is the custom identifier (R1, R2), not _id
            {'$set': update_data}
        )
        return result.modified_count > 0

    def delete_robot(self, robot_id: str) -> bool:
        """Delete a robot by its custom ID (e.g., 'R1')."""
        result = self.robots_collection.delete_one({'id': robot_id})
        return result.deleted_count > 0

    # --- Tasks CRUD ---

    def get_tasks(self) -> List[Dict[str, Any]]:
        """Retrieve all tasks from the database."""
        tasks = list(self.tasks_collection.find())
        for task in tasks:
            task['_id'] = str(task['_id'])
        return tasks

    def add_task(self, task_data: Dict[str, Any]) -> str:
        """Add a new task to the database."""
        # Ensure default fields
        defaults = {
            'x': 0, 'y': 0, 
            'priority': 'medium', 
            'weight': 10, 
            'status': 'pending',
            'assigned_robot': None
        }
        for key, value in defaults.items():
            if key not in task_data:
                task_data[key] = value

        result = self.tasks_collection.insert_one(task_data)
        return str(result.inserted_id)

    def update_task(self, task_id: str, update_data: Dict[str, Any]) -> bool:
        """Update an existing task."""
        if '_id' in update_data:
            del update_data['_id']

        result = self.tasks_collection.update_one(
            {'id': task_id}, 
            {'$set': update_data}
        )
        return result.modified_count > 0

    def delete_task(self, task_id: str) -> bool:
        """Delete a task by its custom ID (e.g., 'T1')."""
        result = self.tasks_collection.delete_one({'id': task_id})
        return result.deleted_count > 0

    # --- Utility ---
    
    def reset_db(self):
        """Clear all data."""
        self.robots_collection.delete_many({})
        self.tasks_collection.delete_many({})

    def save_assignments(self, assignments: List[Dict[str, Any]]):
        """Update robots and tasks with their assignments."""
        # Reset assignments first
        self.robots_collection.update_many({}, {'$set': {'assigned_task': None, 'status': 'idle'}})
        self.tasks_collection.update_many({}, {'$set': {'assigned_robot': None, 'status': 'pending'}})

        for assignment in assignments:
            robot_id = assignment['robot']
            task_id = assignment['task']
            
            self.robots_collection.update_one(
                {'id': robot_id}, 
                {'$set': {'assigned_task': task_id, 'status': 'busy'}}
            )
            self.tasks_collection.update_one(
                {'id': task_id},
                {'$set': {'assigned_robot': robot_id, 'status': 'assigned'}}
            )
