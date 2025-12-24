import subprocess
import json
import os
from pathlib import Path

class PrologExpertSystem:
    """
    Integrates with SWI-Prolog directly via subprocess
    Uses command-line interface to query Prolog rules
    """
    
    def __init__(self, rules_file='rules.pl'):
        # Get absolute path to rules file
        rules_path = Path(__file__).parent / rules_file
        self.rules_file = str(rules_path.resolve())
        self.prolog_path = self.find_swipl()
        self.initialize_prolog_facts()
    
    def find_swipl(self):
        """Find SWI-Prolog executable"""
        # Common locations for SWI-Prolog
        possible_paths = [
            'swipl',  # If in PATH
            '/usr/bin/swipl',  # Linux
            '/usr/local/bin/swipl',  # macOS
            'C:\\Program Files\\swipl\\bin\\swipl.exe',  # Windows
            'C:\\Program Files (x86)\\swipl\\bin\\swipl.exe'
        ]
        
        for path in possible_paths:
            try:
                result = subprocess.run([path, '--version'], 
                                      capture_output=True, 
                                      text=True, 
                                      timeout=2)
                if result.returncode == 0:
                    print(f"Found SWI-Prolog at: {path}")
                    return path
            except (FileNotFoundError, subprocess.TimeoutExpired):
                continue
        
        print("Warning: SWI-Prolog not found. Using fallback Python rules.")
        return None
    
    def initialize_prolog_facts(self):
        """Create/update Prolog facts file"""
        facts_path = Path(__file__).parent / 'facts.pl'
        with open(facts_path, 'w') as f:
            rules_relative = Path(self.rules_file).name
            f.write(f"""% Dynamic facts will be added here during runtime
% This file is auto-generated

% Rules are loaded from {rules_relative}
:- consult('{self.rules_file.replace(chr(92), '/')}').
""")
    
    def query_prolog(self, query):
        """Execute a Prolog query using SWI-Prolog"""
        if not self.prolog_path:
            return None
        
        try:
            # Create a temporary file with the query
            query_path = Path(__file__).parent / 'temp_query.pl'
            with open(query_path, 'w') as f:
                f.write(f":- consult('{self.rules_file.replace(chr(92), '/')}').\n")
                f.write(f":- {query}, halt.\n")
                f.write(":- halt(1).\n")  # Fail case
            
            query_file = str(query_path.resolve())
            
            # Run SWI-Prolog
            result = subprocess.run(
                [self.prolog_path, '-q', '-f', query_file],
                capture_output=True,
                text=True,
                timeout=5,
                cwd=str(Path(__file__).parent)
            )
            
            # Clean up
            if query_path.exists():
                query_path.unlink()
            
            return result.returncode == 0
        
        except Exception as e:
            print(f"Prolog query error: {e}")
            return None
    
    def query_with_output(self, query):
        """Execute Prolog query and capture output"""
        if not self.prolog_path:
            return None
        
        try:
            # Create query that outputs JSON
            query_path = Path(__file__).parent / 'temp_query.pl'
            with open(query_path, 'w') as f:
                f.write(f":- consult('{self.rules_file.replace(chr(92), '/')}').\n")
                f.write(f":- {query}, writeln('SUCCESS'), halt.\n")
                f.write(":- writeln('FAIL'), halt(1).\n")
            
            query_file = str(query_path.resolve())
            result = subprocess.run(
                [self.prolog_path, '-q', '-f', query_file],
                capture_output=True,
                text=True,
                timeout=5,
                cwd=str(Path(__file__).parent)
            )
            
            if query_path.exists():
                query_path.unlink()
            
            return result.stdout.strip()
        
        except Exception as e:
            print(f"Prolog query error: {e}")
            return None
    
    def add_facts(self, robots, tasks):
        """Add current robot and task facts to Prolog knowledge base"""
        facts_content = f":- consult('{self.rules_file.replace(chr(92), '/')}').\n\n"
        
        # Add robot facts
        for robot in robots:
            facts_content += f"robot('{robot['id']}').\n"
            facts_content += f"robot_position('{robot['id']}', {robot['x']}, {robot['y']}).\n"
            facts_content += f"robot_battery('{robot['id']}', {robot['battery']}).\n"
            facts_content += f"robot_max_load('{robot['id']}', {robot['maxLoad']}).\n"
        
        # Add task facts
        for task in tasks:
            facts_content += f"task('{task['id']}').\n"
            facts_content += f"task_position('{task['id']}', {task['x']}, {task['y']}).\n"
            facts_content += f"task_priority('{task['id']}', {task['priority']}).\n"
            facts_content += f"task_weight('{task['id']}', {task['weight']}).\n"
        
        facts_path = Path(__file__).parent / 'facts.pl'
        with open(facts_path, 'w') as f:
            f.write(facts_content)
    
    def check_rules(self, assignments, robots, tasks):
        """Check all expert system rules"""
        warnings = []
        
        # Add current facts to Prolog
        self.add_facts(robots, tasks)
        
        # Check each assignment using Prolog rules (with fallback)
        for assignment in assignments:
            robot_id = assignment['robot']
            task_id = assignment['task']
            
            # Rule 1: Battery Safety Check
            if self.prolog_path:
                query = f"safe_battery('{robot_id}', '{task_id}')"
                result = self.query_prolog(query)
                if result is False:
                    warnings.append({
                        'type': 'critical',
                        'message': f"Prolog Rule: safe_battery({robot_id}, {task_id}) FAILED - Critical battery level",
                        'rule': 'battery_safety',
                        'severity': 'high',
                        'prolog_verified': True
                    })
            
            # Fallback to Python checks
            warnings.extend(self._python_battery_check(assignment, robots, tasks))
            warnings.extend(self._python_priority_check(assignments, tasks))
            warnings.extend(self._python_load_check(assignment, robots, tasks))
            warnings.extend(self._python_distance_check(assignment))
        
        # Check overall constraints
        if self.prolog_path:
            # Check if all high priority tasks covered
            high_priority_query = "all_urgent_covered"
            result = self.query_prolog(high_priority_query)
            if result is False:
                warnings.append({
                    'type': 'alert',
                    'message': 'Prolog Rule: all_urgent_covered FAILED - Not all high priority tasks assigned',
                    'rule': 'priority_coverage',
                    'severity': 'critical',
                    'prolog_verified': True
                })
        
        return warnings
    
    def _python_battery_check(self, assignment, robots, tasks):
        """Fallback battery safety check in Python"""
        warnings = []
        robot = next((r for r in robots if r['id'] == assignment['robot']), None)
        
        if robot:
            remaining_battery = robot['battery'] - assignment['batteryNeeded']
            
            if remaining_battery < 20:
                warnings.append({
                    'type': 'critical',
                    'message': f"Python Rule: battery_safety({assignment['robot']}, {assignment['task']}) - Remaining battery {remaining_battery:.1f}% < 20%",
                    'rule': 'battery_safety',
                    'severity': 'high',
                    'prolog_verified': False
                })
            elif assignment['batteryNeeded'] > robot['battery'] * 0.8:
                warnings.append({
                    'type': 'warning',
                    'message': f"Python Rule: high_battery_usage({assignment['robot']}, {assignment['task']}) - Using {assignment['batteryNeeded']:.1f}% battery",
                    'rule': 'battery_warning',
                    'severity': 'medium',
                    'prolog_verified': False
                })
        
        return warnings
    
    def _python_priority_check(self, assignments, tasks):
        """Check priority coverage"""
        warnings = []
        high_priority_tasks = [t for t in tasks if t['priority'] == 'high']
        assigned_tasks = {a['task'] for a in assignments}
        
        unassigned_high_priority = [
            t for t in high_priority_tasks
            if t['id'] not in assigned_tasks
        ]
        
        if unassigned_high_priority:
            warnings.append({
                'type': 'alert',
                'message': f"Python Rule: urgent_task_coverage - {len(unassigned_high_priority)} high priority tasks unassigned: {', '.join(t['id'] for t in unassigned_high_priority)}",
                'rule': 'priority_violation',
                'severity': 'critical',
                'prolog_verified': False
            })
        
        return warnings
    
    def _python_load_check(self, assignment, robots, tasks):
        """Check load capacity"""
        warnings = []
        robot = next((r for r in robots if r['id'] == assignment['robot']), None)
        task = next((t for t in tasks if t['id'] == assignment['task']), None)
        
        if robot and task:
            load_percentage = (task['weight'] / robot['maxLoad']) * 100
            
            if load_percentage > 95:
                warnings.append({
                    'type': 'critical',
                    'message': f"Python Rule: overload_risk({assignment['robot']}, {assignment['task']}) - {load_percentage:.1f}% of max load",
                    'rule': 'load_capacity',
                    'severity': 'high',
                    'prolog_verified': False
                })
            elif load_percentage > 90:
                warnings.append({
                    'type': 'warning',
                    'message': f"Python Rule: high_load({assignment['robot']}, {assignment['task']}) - {load_percentage:.1f}% of max load",
                    'rule': 'load_capacity',
                    'severity': 'medium',
                    'prolog_verified': False
                })
        
        return warnings
    
    def _python_distance_check(self, assignment):
        """Check for long distance warnings"""
        warnings = []
        
        if assignment['distance'] > 12:
            warnings.append({
                'type': 'info',
                'message': f"Python Rule: long_distance({assignment['robot']}, {assignment['task']}) - {assignment['distance']} units travel",
                'rule': 'distance_warning',
                'severity': 'low',
                'prolog_verified': False
            })
        
        return warnings
    
    def test_prolog_connection(self):
        """Test if Prolog is working"""
        if not self.prolog_path:
            return False, "SWI-Prolog not found"
        
        try:
            result = self.query_prolog("true")
            if result:
                return True, "SWI-Prolog connected successfully"
            else:
                return False, "Prolog query failed"
        except Exception as e:
            return False, f"Error: {str(e)}"