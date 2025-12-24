import heapq

class PathPlanner:
    def __init__(self, grid_size=15):
        self.grid_size = grid_size
    
    def calculate_paths(self, assignments, robots, tasks):
        """Calculate optimal paths for all assignments"""
        paths = []
        
        # Calculate grid size dynamically based on coordinates
        max_x = max([r['x'] for r in robots] + [t['x'] for t in tasks]) if robots and tasks else 10
        max_y = max([r['y'] for r in robots] + [t['y'] for t in tasks]) if robots and tasks else 10
        dynamic_grid_size = max(max_x, max_y) + 2  # Add padding
        
        for assignment in assignments:
            robot = next((r for r in robots if r['id'] == assignment['robot']), None)
            task = next((t for t in tasks if t['id'] == assignment['task']), None)
            
            if robot and task:
                # Convert 1-indexed coordinates to 0-indexed for pathfinding
                start = (robot['x'] - 1, robot['y'] - 1)
                goal = (task['x'] - 1, task['y'] - 1)
                path = self.a_star(start, goal, dynamic_grid_size)
                # Convert back to 1-indexed for display
                path = [(x + 1, y + 1) for x, y in path]
                
                paths.append({
                    'robot': assignment['robot'],
                    'task': assignment['task'],
                    'path': path,
                    'length': len(path)
                })
        
        return paths
    
    def a_star(self, start, goal, grid_size=None):
        """A* pathfinding algorithm"""
        if grid_size is None:
            grid_size = self.grid_size
        
        def heuristic(a, b):
            return abs(b[0] - a[0]) + abs(b[1] - a[1])
        
        frontier = []
        heapq.heappush(frontier, (0, start))
        came_from = {start: None}
        cost_so_far = {start: 0}
        
        while frontier:
            current = heapq.heappop(frontier)[1]
            
            if current == goal:
                break
            
            # Get neighbors (4-directional)
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                neighbor = (current[0] + dx, current[1] + dy)
                
                # Check bounds
                if 0 <= neighbor[0] < grid_size and 0 <= neighbor[1] < grid_size:
                    new_cost = cost_so_far[current] + 1
                    
                    if neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]:
                        cost_so_far[neighbor] = new_cost
                        priority = new_cost + heuristic(goal, neighbor)
                        heapq.heappush(frontier, (priority, neighbor))
                        came_from[neighbor] = current
        
        # Reconstruct path
        path = []
        current = goal
        while current is not None:
            path.append(current)
            current = came_from.get(current)
        path.reverse()
        
        return path