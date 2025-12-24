from flask import Flask, request, jsonify
from flask_cors import CORS
from csp_solver import CSPSolver
from ga_optimizer import GeneticAlgorithm
from prolog_interface import PrologExpertSystem
from path_planner import PathPlanner
from mongodb import MongoDBManager
import json

app = Flask(__name__)
CORS(app)

# Initialize components
csp_solver = CSPSolver()
ga_optimizer = GeneticAlgorithm()
prolog_system = PrologExpertSystem()
path_planner = PathPlanner()

# Initialize MongoDB
try:
    mongo_manager = MongoDBManager()
    print("MongoDB connection initialized")
except Exception as e:
    print(f"Warning: MongoDB connection failed: {e}")
    mongo_manager = None

@app.route('/')
def home():
    """API Home"""
    return jsonify({
        'message': 'Smart Warehouse Robot Management API',
        'version': '1.0.0',
        'endpoints': {
            'optimize': '/api/optimize',
            'validate': '/api/validate',
            'test_prolog': '/api/test-prolog'
        }
    })

@app.route('/api/optimize', methods=['POST'])
def optimize():
    """Main endpoint - runs full optimization pipeline"""
    try:
        data = request.json
        robots = data.get('robots', [])
        tasks = data.get('tasks', [])
        strategy = data.get('strategy', 'balanced')
        
        print(f"Received optimization request: {len(robots)} robots, {len(tasks)} tasks, Strategy: {strategy}")
        
        # Step 1: CSP - Find feasible assignments
        print("Step 1: Running CSP Solver...")
        feasible_assignments = csp_solver.find_feasible_assignments(robots, tasks)
        
        if not feasible_assignments:
            return jsonify({
                'success': False,
                'message': 'No feasible assignments found',
                'assignments': [],
                'warnings': [{
                    'type': 'error', 
                    'message': 'No valid robot-task combinations possible with current constraints', 
                    'rule': 'csp_failure',
                    'severity': 'critical'
                }],
                'metrics': {
                    'totalDistance': 0,
                    'totalBattery': 0,
                    'assignedTasks': 0,
                    'highPriorityCount': 0,
                    'efficiency': 0
                }
            })
        
        print(f"CSP found {len(feasible_assignments)} feasible assignments")
        
        # Step 2: GA - Optimize schedule
        print("Step 2: Running Genetic Algorithm...")
        optimized_schedule = ga_optimizer.optimize(feasible_assignments, robots, tasks, strategy=strategy)
        print(f"GA optimized to {len(optimized_schedule)} assignments")
        
        # Step 3: Prolog - Check rules and generate warnings
        print("Step 3: Running Prolog Expert System...")
        warnings = prolog_system.check_rules(optimized_schedule, robots, tasks)
        print(f"Prolog generated {len(warnings)} warnings")
        
        # Step 4: Calculate paths
        print("Step 4: Calculating optimal paths...")
        paths = path_planner.calculate_paths(optimized_schedule, robots, tasks)
        
        # Step 5: Calculate metrics
        metrics = calculate_metrics(optimized_schedule, robots, tasks)
        
        # Save assignments to DB if possible
        if mongo_manager:
            try:
                mongo_manager.save_assignments(optimized_schedule)
                print("Assignments saved to MongoDB")
            except Exception as e:
                print(f"Failed to save assignments to DB: {e}")

        print("Optimization complete!")
        
        return jsonify({
            'success': True,
            'assignments': optimized_schedule,
            'warnings': warnings,
            'paths': paths,
            'metrics': metrics
        })
        
    except Exception as e:
        print(f"Error in optimization: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/validate', methods=['POST'])
def validate_assignment():
    """Validate a specific robot-task assignment"""
    data = request.json
    robot = data.get('robot')
    task = data.get('task')
    
    result = csp_solver.validate_assignment(robot, task)
    
    return jsonify(result)

@app.route('/api/test-prolog', methods=['GET'])
def test_prolog():
    """Test Prolog connection"""
    success, message = prolog_system.test_prolog_connection()
    
    return jsonify({
        'success': success,
        'message': message,
        'prolog_path': prolog_system.prolog_path
    })

@app.route('/api/prolog-query', methods=['POST'])
def prolog_query():
    """Execute custom Prolog query"""
    data = request.json
    query = data.get('query', '')
    
    if not query:
        return jsonify({'success': False, 'error': 'No query provided'})
    
    result = prolog_system.query_with_output(query)
    
    return jsonify({
        'success': result is not None,
        'result': result
    })

# --- MongoDB Endpoints ---

@app.route('/api/db/robots', methods=['GET', 'POST'])
def handle_db_robots():
    if not mongo_manager:
        return jsonify({'error': 'Database not connected'}), 503

    if request.method == 'GET':
        return jsonify(mongo_manager.get_robots())
    
    elif request.method == 'POST':
        data = request.json
        new_id = mongo_manager.add_robot(data)
        return jsonify({'success': True, 'id': new_id})

@app.route('/api/db/robots/<robot_id>', methods=['PUT', 'DELETE'])
def handle_db_robot_item(robot_id):
    if not mongo_manager:
        return jsonify({'error': 'Database not connected'}), 503

    if request.method == 'PUT':
        success = mongo_manager.update_robot(robot_id, request.json)
        return jsonify({'success': success})
    
    elif request.method == 'DELETE':
        success = mongo_manager.delete_robot(robot_id)
        return jsonify({'success': success})

@app.route('/api/db/tasks', methods=['GET', 'POST'])
def handle_db_tasks():
    if not mongo_manager:
        return jsonify({'error': 'Database not connected'}), 503

    if request.method == 'GET':
        return jsonify(mongo_manager.get_tasks())
    
    elif request.method == 'POST':
        data = request.json
        new_id = mongo_manager.add_task(data)
        return jsonify({'success': True, 'id': new_id})

@app.route('/api/db/tasks/<task_id>', methods=['PUT', 'DELETE'])
def handle_db_task_item(task_id):
    if not mongo_manager:
        return jsonify({'error': 'Database not connected'}), 503

    if request.method == 'PUT':
        success = mongo_manager.update_task(task_id, request.json)
        return jsonify({'success': success})
    
    elif request.method == 'DELETE':
        success = mongo_manager.delete_task(task_id)
        return jsonify({'success': success})

@app.route('/api/db/reset', methods=['POST'])
def reset_db():
    if not mongo_manager:
        return jsonify({'error': 'Database not connected'}), 503
    
    mongo_manager.reset_db()
    
    # Repopulate with default data for demonstration if empty
    # (Optional: Logic to seed DB could go here)
    
    return jsonify({'success': True, 'message': 'Database reset'})



def calculate_metrics(assignments, robots, tasks):
    """Calculate performance metrics"""
    if not assignments:
        return {
            'totalDistance': 0,
            'totalBattery': 0,
            'assignedTasks': 0,
            'highPriorityCount': 0,
            'efficiency': 0
        }
    
    total_distance = sum(a['distance'] for a in assignments)
    total_battery = sum(a['batteryNeeded'] for a in assignments)
    
    high_priority_count = sum(
        1 for a in assignments 
        if any(t['id'] == a['task'] and t['priority'] == 'high' for t in tasks)
    )
    
    efficiency = (len(assignments) / len(tasks)) * 100 if tasks else 0
    
    return {
        'totalDistance': total_distance,
        'totalBattery': round(total_battery, 2),
        'assignedTasks': len(assignments),
        'highPriorityCount': high_priority_count,
        'efficiency': round(efficiency, 2)
    }

def seed_database_if_empty():
    """Populate database with default data if empty"""
    if not mongo_manager:
        print("Skipping seed: No DB connection")
        return
    
    try:
        robots = mongo_manager.get_robots()
        tasks = mongo_manager.get_tasks()
        
        if not robots and not tasks:
            print("Database empty. Seeding with default scenario...")
            # Seed robots (Balanced Scenario)
            default_robots = [
                { 'id': 'R1', 'x': 2, 'y': 2, 'battery': 100, 'status': 'idle' },
                { 'id': 'R2', 'x': 8, 'y': 2, 'battery': 100, 'status': 'idle' },
                { 'id': 'R3', 'x': 5, 'y': 8, 'battery': 100, 'status': 'idle' }
            ]
            for r in default_robots:
                mongo_manager.add_robot(r)
                
            # Seed tasks (Balanced Scenario)
            default_tasks = [
                { 'id': 'T1', 'x': 3, 'y': 5, 'priority': 'high', 'weight': 50 },
                { 'id': 'T2', 'x': 7, 'y': 3, 'priority': 'medium', 'weight': 30 },
                { 'id': 'T3', 'x': 2, 'y': 9, 'priority': 'low', 'weight': 20 },
                { 'id': 'T4', 'x': 9, 'y': 8, 'priority': 'medium', 'weight': 40 },
                { 'id': 'T5', 'x': 5, 'y': 5, 'priority': 'high', 'weight': 60 }
            ]
            for t in default_tasks:
                mongo_manager.add_task(t)
                
            print("Database seeded successfully!")
    except Exception as e:
        print(f"Error seeding database: {e}")

if __name__ == '__main__':
    print("=" * 60)
    print("Starting Smart Warehouse Robot Management API")
    print("=" * 60)
    
    # Test Prolog connection
    success, message = prolog_system.test_prolog_connection()
    print(f"Prolog Status: {message}")
    
    # Seed Database
    seed_database_if_empty()

    print("Server running on http://localhost:5000")
    print("=" * 60)
    
    app.run(debug=True, port=5000, host='0.0.0.0')