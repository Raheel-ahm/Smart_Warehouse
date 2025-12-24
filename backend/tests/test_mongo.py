from mongodb import MongoDBManager
import time

def test_mongo():
    print("Testing MongoDB Integration...")
    
    try:
        db = MongoDBManager()
        
        # 0. Reset
        print("\n0. Resetting DB...")
        db.reset_db()
        
        # 1. Add Robot
        print("\n1. Adding Robot...")
        r1 = {'id': 'R1', 'x': 1, 'y': 1, 'battery': 100, 'maxLoad': 50, 'status': 'idle'}
        db.add_robot(r1)
        
        robots = db.get_robots()
        print(f"Robots count: {len(robots)}")
        assert len(robots) == 1
        assert robots[0]['id'] == 'R1'
        print("PASS: Add Robot")
        
        # 2. Add Task
        print("\n2. Adding Task...")
        t1 = {'id': 'T1', 'x': 5, 'y': 5, 'priority': 'high', 'weight': 20, 'status': 'pending'}
        db.add_task(t1)
        
        tasks = db.get_tasks()
        print(f"Tasks count: {len(tasks)}")
        assert len(tasks) == 1
        assert tasks[0]['id'] == 'T1'
        print("PASS: Add Task")
        
        # 3. Update Robot
        print("\n3. Updating Robot...")
        db.update_robot('R1', {'battery': 90})
        robots = db.get_robots()
        assert robots[0]['battery'] == 90
        print("PASS: Update Robot")
        
        # 4. Delete Task
        print("\n4. Deleting Task...")
        db.delete_task('T1')
        tasks = db.get_tasks()
        assert len(tasks) == 0
        print("PASS: Delete Task")
        
        print("\nALL TESTS PASSED!")
        
    except Exception as e:
        print(f"\nFATAL ERROR: {e}")
        # Hint: Is MongoDB running?
        
if __name__ == "__main__":
    test_mongo()
