% ============================================
% SMART WAREHOUSE EXPERT SYSTEM RULES
% SWI-Prolog Rule Base
% ============================================

% Load facts dynamically
:- dynamic robot/1.
:- dynamic robot_position/3.
:- dynamic robot_battery/2.
:- dynamic robot_max_load/2.
:- dynamic task/1.
:- dynamic task_position/3.
:- dynamic task_priority/2.
:- dynamic task_weight/2.
:- dynamic assigned/2.

% ============================================
% UTILITY PREDICATES
% ============================================

% Calculate Manhattan distance
manhattan_distance(X1, Y1, X2, Y2, Distance) :-
    Distance is abs(X2 - X1) + abs(Y2 - Y1).

% Calculate battery needed for a task
battery_needed(Distance, Needed) :-
    Needed is Distance * 2 + 10.

% Get distance between robot and task
robot_task_distance(RobotID, TaskID, Distance) :-
    robot_position(RobotID, RX, RY),
    task_position(TaskID, TX, TY),
    manhattan_distance(RX, RY, TX, TY, Distance).

% ============================================
% CONSTRAINT CHECKING RULES
% ============================================

% Check if robot has sufficient battery for task
battery_sufficient(RobotID, TaskID) :-
    robot_battery(RobotID, Battery),
    robot_task_distance(RobotID, TaskID, Distance),
    battery_needed(Distance, Needed),
    Battery >= Needed.

% Check if battery will remain safe after task
safe_battery(RobotID, TaskID) :-
    robot_battery(RobotID, Battery),
    robot_task_distance(RobotID, TaskID, Distance),
    battery_needed(Distance, Needed),
    Remaining is Battery - Needed,
    Remaining >= 20.

% Check if robot can carry task weight
load_capacity_ok(RobotID, TaskID) :-
    robot_max_load(RobotID, MaxLoad),
    task_weight(TaskID, Weight),
    Weight =< MaxLoad.

% Check if load is within safe limits (90%)
safe_load(RobotID, TaskID) :-
    robot_max_load(RobotID, MaxLoad),
    task_weight(TaskID, Weight),
    SafeLoad is MaxLoad * 0.9,
    Weight =< SafeLoad.

% Main feasibility check - robot can do task
can_do_task(RobotID, TaskID) :-
    robot(RobotID),
    task(TaskID),
    battery_sufficient(RobotID, TaskID),
    load_capacity_ok(RobotID, TaskID).

% Safe assignment (stricter constraints)
safe_assignment(RobotID, TaskID) :-
    can_do_task(RobotID, TaskID),
    safe_battery(RobotID, TaskID),
    safe_load(RobotID, TaskID).

% ============================================
% PRIORITY RULES
% ============================================

% Check if task is urgent
urgent_task(TaskID) :-
    task_priority(TaskID, high).

% Check if task is medium priority
medium_task(TaskID) :-
    task_priority(TaskID, medium).

% Check if task is low priority
low_priority_task(TaskID) :-
    task_priority(TaskID, low).

% Get priority value for comparison
priority_value(high, 3).
priority_value(medium, 2).
priority_value(low, 1).

% Compare task priorities
higher_priority(Task1, Task2) :-
    task_priority(Task1, P1),
    task_priority(Task2, P2),
    priority_value(P1, V1),
    priority_value(P2, V2),
    V1 > V2.

% ============================================
% ASSIGNMENT VALIDATION RULES
% ============================================

% Check if assignment respects priority
priority_respected(RobotID, TaskID) :-
    task_priority(TaskID, Priority),
    (Priority = high -> safe_assignment(RobotID, TaskID) ; can_do_task(RobotID, TaskID)).

% Check if all urgent tasks are covered
all_urgent_covered :-
    \+ (urgent_task(TaskID), \+ assigned(_, TaskID)).

% Check if no robot is overworked
no_overwork :-
    \+ (robot(RobotID), assigned(RobotID, T1), assigned(RobotID, T2), T1 \= T2).

% ============================================
% COLLISION AND PATH RULES
% ============================================

% Check if two paths might intersect
paths_may_intersect(Robot1, Task1, Robot2, Task2) :-
    robot_position(Robot1, R1X, R1Y),
    task_position(Task1, T1X, T1Y),
    robot_position(Robot2, R2X, R2Y),
    task_position(Task2, T2X, T2Y),
    % Simple check: if bounding boxes overlap
    max(R1X, T1X, Max1X), min(R1X, T1X, Min1X),
    max(R1Y, T1Y, Max1Y), min(R1Y, T1Y, Min1Y),
    max(R2X, T2X, Max2X), min(R2X, T2X, Min2X),
    max(R2Y, T2Y, Max2Y), min(R2Y, T2Y, Min2Y),
    % Check overlap
    \+ (Max1X < Min2X ; Max2X < Min1X ; Max1Y < Min2Y ; Max2Y < Min1Y).

% Helper predicates for collision detection
max(A, B, A) :- A >= B, !.
max(_, B, B).

min(A, B, A) :- A =< B, !.
min(_, B, B).

% No collision between assignments
no_collision(Robot1, Task1, Robot2, Task2) :-
    \+ paths_may_intersect(Robot1, Task1, Robot2, Task2).

% ============================================
% DISTANCE AND EFFICIENCY RULES
% ============================================

% Check if distance is reasonable (< 12 units)
reasonable_distance(RobotID, TaskID) :-
    robot_task_distance(RobotID, TaskID, Distance),
    Distance < 12.

% Find closest robot to task
closest_robot(TaskID, RobotID) :-
    task(TaskID),
    robot(RobotID),
    can_do_task(RobotID, TaskID),
    robot_task_distance(RobotID, TaskID, Distance),
    \+ (robot(OtherRobot), 
        OtherRobot \= RobotID,
        can_do_task(OtherRobot, TaskID),
        robot_task_distance(OtherRobot, TaskID, OtherDistance),
        OtherDistance < Distance).

% ============================================
% OPTIMIZATION SUGGESTIONS
% ============================================

% Suggest best robot for task
best_robot_for_task(TaskID, RobotID) :-
    urgent_task(TaskID),
    closest_robot(TaskID, RobotID),
    safe_assignment(RobotID, TaskID).

% Alternative: any safe robot if no close one
alternative_robot(TaskID, RobotID) :-
    task(TaskID),
    robot(RobotID),
    can_do_task(RobotID, TaskID),
    \+ assigned(RobotID, _).

% ============================================
% REPORTING PREDICATES
% ============================================

% List all feasible assignments
feasible_assignment(RobotID, TaskID) :-
    robot(RobotID),
    task(TaskID),
    can_do_task(RobotID, TaskID),
    \+ assigned(RobotID, _),
    \+ assigned(_, TaskID).

% Count feasible assignments
count_feasible(Count) :-
    findall(1, feasible_assignment(_, _), List),
    length(List, Count).

% List warnings for an assignment
assignment_warning(RobotID, TaskID, Warning) :-
    can_do_task(RobotID, TaskID),
    (
        (\+ safe_battery(RobotID, TaskID), Warning = 'Low battery warning') ;
        (\+ safe_load(RobotID, TaskID), Warning = 'High load warning') ;
        (\+ reasonable_distance(RobotID, TaskID), Warning = 'Long distance warning')
    ).

% ============================================
% QUERY HELPERS
% ============================================

% Test if system is working
system_check :- 
    write('Prolog Expert System Online'), nl,
    robot(R), 
    write('Found robot: '), write(R), nl,
    fail.
system_check :- 
    write('System check complete'), nl.

% Print all robots
list_robots :-
    robot(R),
    robot_battery(R, B),
    robot_max_load(R, L),
    format('Robot: ~w, Battery: ~w%, MaxLoad: ~wkg~n', [R, B, L]),
    fail.
list_robots.

% Print all tasks
list_tasks :-
    task(T),
    task_priority(T, P),
    task_weight(T, W),
    format('Task: ~w, Priority: ~w, Weight: ~wkg~n', [T, P, W]),
    fail.
list_tasks.

% ============================================
% END OF RULES
% ============================================