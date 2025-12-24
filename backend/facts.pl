:- consult('C:/Users/rahil/Desktop/Warehouse Automation/backend/rules.pl').

robot('R1').
robot_position('R1', 1, 1).
robot_battery('R1', 20).
robot_max_load('R1', 50).
robot('R2').
robot_position('R2', 10, 1).
robot_battery('R2', 30).
robot_max_load('R2', 50).
robot('R3').
robot_position('R3', 1, 10).
robot_battery('R3', 25).
robot_max_load('R3', 50).
robot('R4').
robot_position('R4', 10, 10).
robot_battery('R4', 100).
robot_max_load('R4', 50).
robot('R12').
robot_position('R12', 5, 6).
robot_battery('R12', 70).
robot_max_load('R12', 50).
robot('R8').
robot_position('R8', 6, 9).
robot_battery('R8', 80).
robot_max_load('R8', 50).
task('T1').
task_position('T1', 5, 5).
task_priority('T1', high).
task_weight('T1', 20).
task('T2').
task_position('T2', 6, 6).
task_priority('T2', high).
task_weight('T2', 20).
task('T3').
task_position('T3', 4, 4).
task_priority('T3', medium).
task_weight('T3', 20).
task('T4').
task_position('T4', 7, 7).
task_priority('T4', medium).
task_weight('T4', 20).
task('T5').
task_position('T5', 2, 3).
task_priority('T5', high).
task_weight('T5', 10).
task('T7').
task_position('T7', 6, 7).
task_priority('T7', medium).
task_weight('T7', 10).
task('T10').
task_position('T10', 6, 6).
task_priority('T10', high).
task_weight('T10', 30).
