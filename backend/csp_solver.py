"""
Constraint Satisfaction Problem Solver
Finds feasible robot-task assignments based on constraints
"""

import math
from constraint import Problem, AllDifferentConstraint

class CSPSolver:
    def __init__(self):
        self.constraints = {
            'battery_threshold': 0.8,
            'distance_multiplier': 2,
            'execution_cost': 10
        }
    
    def calculate_distance(self, x1, y1, x2, y2):
        """Manhattan distance calculation"""
        return abs(x2 - x1) + abs(y2 - y1)
    
    def calculate_battery_needed(self, distance):
        """Calculate battery needed for task completion"""
        return distance * self.constraints['distance_multiplier'] + self.constraints['execution_cost']
    
    def can_do_task(self, robot, task):
        """
        Check if robot can perform task (CSP constraint checking)
        
        Constraints:
        1. Battery sufficient for travel + execution
        2. Load capacity adequate for task weight
        """
        distance = self.calculate_distance(robot['x'], robot['y'], task['x'], task['y'])
        battery_needed = self.calculate_battery_needed(distance)
        
        # Apply constraints
        battery_sufficient = robot['battery'] >= battery_needed
        load_capacity_ok = robot['maxLoad'] >= task['weight']
        
        return {
            'feasible': battery_sufficient and load_capacity_ok,
            'distance': distance,
            'batteryNeeded': battery_needed,
            'reasons': {
                'battery': battery_sufficient,
                'load': load_capacity_ok
            }
        }
    
    def find_feasible_assignments(self, robots, tasks):
        """
        Find all feasible robot-task assignments
        Returns list of valid (robot, task) pairs
        """
        feasible = []
        
        for robot in robots:
            for task in tasks:
                if task.get('status') == 'pending':
                    check = self.can_do_task(robot, task)
                    
                    if check['feasible']:
                        feasible.append({
                            'robot': robot['id'],
                            'task': task['id'],
                            'distance': check['distance'],
                            'batteryNeeded': check['batteryNeeded'],
                            'priority': task['priority'],
                            'weight': task['weight']
                        })
        
        return feasible
    
    def validate_assignment(self, robot, task):
        """Validate a specific assignment"""
        return self.can_do_task(robot, task)
    
    def solve_with_constraint_library(self, robots, tasks):
        """
        Alternative: Use python-constraint library for complex CSP
        This demonstrates academic CSP solving approach
        """
        problem = Problem()
        
        # Variables: each task is a variable
        task_ids = [t['id'] for t in tasks]
        robot_ids = [r['id'] for r in robots]
        
        # Domain: each task can be assigned to any feasible robot
        for task in tasks:
            feasible_robots = []
            for robot in robots:
                if self.can_do_task(robot, task)['feasible']:
                    feasible_robots.append(robot['id'])
            
            if feasible_robots:
                problem.addVariable(task['id'], feasible_robots)
        
        # Constraint: No robot assigned to multiple tasks (simplified)
        # In real scenario, this would be more complex
        
        solutions = problem.getSolutions()
        return solutions[:10]  # Return top 10 solutions

    def get_constraint_statistics(self, robots, tasks):
        """Get statistics about constraints"""
        total_combinations = len(robots) * len(tasks)
        feasible = self.find_feasible_assignments(robots, tasks)
        
        return {
            'total_combinations': total_combinations,
            'feasible_combinations': len(feasible),
            'constraint_satisfaction_rate': (len(feasible) / total_combinations * 100) if total_combinations > 0 else 0
        }