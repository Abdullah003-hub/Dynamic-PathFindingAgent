import tkinter as tk
from tkinter import ttk, messagebox
import heapq
from collections import deque
import math
import time
import random
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Tuple, Set, Optional
import threading


class NodeState(Enum):
    """Enum for node states"""
    EMPTY = 0
    OBSTACLE = 1
    START = 2
    GOAL = 3
    FRONTIER = 4
    VISITED = 5
    PATH = 6


class Heuristic(Enum):
    """Available heuristic functions"""
    MANHATTAN = "Manhattan"
    EUCLIDEAN = "Euclidean"


class Algorithm(Enum):
    """Available search algorithms"""
    ASTAR = "A*"
    GBFS = "Greedy Best-First"


@dataclass
class SearchMetrics:
    """Store search performance metrics"""
    nodes_visited: int = 0
    path_cost: float = 0
    execution_time: float = 0
    path_length: int = 0
    frontier_size: int = 0


@dataclass
class Node:
    """Node in the grid with search state"""
    row: int
    col: int
    g: float = float('inf')  # Cost from start
    h: float = 0  # Heuristic estimate to goal
    f: float = float('inf')  # Total cost (g + h)
    parent: Optional['Node'] = None
    
    def __lt__(self, other):
        """Compare nodes for priority queue"""
        if abs(self.f - other.f) < 1e-10:
            return self.h < other.h
        return self.f < other.f
    
    def __eq__(self, other):
        return self.row == other.row and self.col == other.col
    
    def __hash__(self):
        return hash((self.row, self.col))


class GridEnvironment:
    """Manages the grid environment with dynamic obstacles"""
    
    def __init__(self, rows: int, cols: int, obstacle_density: float = 0.2):
        self.rows = rows
        self.cols = cols
        self.obstacle_density = obstacle_density
        self.grid = [[NodeState.EMPTY for _ in range(cols)] for _ in range(rows)]
        self.start = None
        self.goal = None
        self.dynamic_obstacles_spawned = set()
    
    def generate_random_map(self):
        """Generate a random maze with obstacles"""
        self.grid = [[NodeState.EMPTY for _ in range(self.cols)] for _ in range(self.rows)]
        
        for i in range(self.rows):
            for j in range(self.cols):
                if random.random() < self.obstacle_density:
                    self.grid[i][j] = NodeState.OBSTACLE
        
        # Ensure start and goal are not obstacles
        if self.start:
            self.grid[self.start[0]][self.start[1]] = NodeState.START
        if self.goal:
            self.grid[self.goal[0]][self.goal[1]] = NodeState.GOAL
    
    def set_start(self, row: int, col: int):
        """Set the start position"""
        if self.start:
            self.grid[self.start[0]][self.start[1]] = NodeState.EMPTY
        self.start = (row, col)
        self.grid[row][col] = NodeState.START
    
    def set_goal(self, row: int, col: int):
        """Set the goal position"""
        if self.goal:
            self.grid[self.goal[0]][self.goal[1]] = NodeState.EMPTY
        self.goal = (row, col)
        self.grid[row][col] = NodeState.GOAL
    
    def toggle_obstacle(self, row: int, col: int):
        """Toggle obstacle at position"""
        if (row, col) not in [self.start, self.goal]:
            if self.grid[row][col] == NodeState.OBSTACLE:
                self.grid[row][col] = NodeState.EMPTY
            else:
                self.grid[row][col] = NodeState.OBSTACLE
    
    def is_walkable(self, row: int, col: int) -> bool:
        """Check if a cell is walkable"""
        if row < 0 or row >= self.rows or col < 0 or col >= self.cols:
            return False
        state = self.grid[row][col]
        return state != NodeState.OBSTACLE
    
    def get_neighbors(self, row: int, col: int, diagonal: bool = True) -> List[Tuple[int, int]]:
        """Get valid neighboring cells"""
        neighbors = [
            (row - 1, col),      # Up
            (row + 1, col),      # Down
            (row, col - 1),      # Left
            (row, col + 1),      # Right
        ]
        
        if diagonal:
            neighbors.extend([
                (row - 1, col - 1),  # Up-Left
                (row - 1, col + 1),  # Up-Right
                (row + 1, col - 1),  # Down-Left
                (row + 1, col + 1),  # Down-Right
            ])
        
        return [(r, c) for r, c in neighbors if self.is_walkable(r, c)]
    
    def spawn_dynamic_obstacle(self, spawn_probability: float = 0.05) -> Optional[Tuple[int, int]]:
        """Randomly spawn a new obstacle"""
        if random.random() < spawn_probability:
            while True:
                r = random.randint(0, self.rows - 1)
                c = random.randint(0, self.cols - 1)
                if (r, c) not in [self.start, self.goal] and self.grid[r][c] == NodeState.EMPTY:
                    self.grid[r][c] = NodeState.OBSTACLE
                    self.dynamic_obstacles_spawned.add((r, c))
                    return (r, c)
        return None
    
    def clear_dynamic_obstacles(self):
        """Clear all dynamically spawned obstacles"""
        for r, c in self.dynamic_obstacles_spawned:
            self.grid[r][c] = NodeState.EMPTY
        self.dynamic_obstacles_spawned.clear()


class PathfindingAgent:
    """Implements A* and Greedy Best-First Search algorithms"""
    
    def __init__(self, environment: GridEnvironment):
        self.env = environment
        self.metrics = SearchMetrics()
        self.frontier = []
        self.visited = set()
        self.node_map = {}
    
    def heuristic(self, row: int, col: int, heuristic_type: Heuristic) -> float:
        """Calculate heuristic distance to goal"""
        if not self.env.goal:
            return 0
        
        goal_row, goal_col = self.env.goal
        dr = abs(row - goal_row)
        dc = abs(col - goal_col)
        
        if heuristic_type == Heuristic.MANHATTAN:
            return dr + dc
        elif heuristic_type == Heuristic.EUCLIDEAN:
            return math.sqrt(dr**2 + dc**2)
        
        return 0
    
    def get_node(self, row: int, col: int) -> Node:
        """Get or create a node"""
        key = (row, col)
        if key not in self.node_map:
            self.node_map[key] = Node(row, col)
        return self.node_map[key]
    
    def reconstruct_path(self, current: Node) -> List[Tuple[int, int]]:
        """Reconstruct path from start to current node"""
        path = []
        while current:
            path.append((current.row, current.col))
            current = current.parent
        return list(reversed(path))
    
    def search(self, algorithm: Algorithm, heuristic_type: Heuristic, 
               diagonal: bool = True) -> Tuple[Optional[List[Tuple[int, int]]], SearchMetrics]:
        """Execute A* or GBFS search"""
        if not self.env.start or not self.env.goal:
            return None, self.metrics
        
        start_time = time.time()
        self.frontier = []
        self.visited = set()
        self.node_map = {}
        
        start_node = self.get_node(self.env.start[0], self.env.start[1])
        start_node.g = 0
        start_node.h = self.heuristic(start_node.row, start_node.col, heuristic_type)
        start_node.f = start_node.h if algorithm == Algorithm.GBFS else start_node.g + start_node.h
        
        heapq.heappush(self.frontier, (start_node.f, id(start_node), start_node))
        
        while self.frontier:
            _, _, current = heapq.heappop(self.frontier)
            
            if (current.row, current.col) in self.visited:
                continue
            
            self.visited.add((current.row, current.col))
            self.metrics.nodes_visited += 1
            
            if (current.row, current.col) == self.env.goal:
                path = self.reconstruct_path(current)
                self.metrics.path_length = len(path)
                self.metrics.path_cost = current.g
                self.metrics.execution_time = (time.time() - start_time) * 1000
                self.metrics.frontier_size = len(self.frontier)
                return path, self.metrics
            
            for next_row, next_col in self.env.get_neighbors(current.row, current.col, diagonal):
                if (next_row, next_col) in self.visited:
                    continue
                
                # Calculate movement cost (diagonal = sqrt(2), straight = 1)
                move_cost = 1.414 if abs(next_row - current.row) + abs(next_col - current.col) == 2 else 1
                new_g = current.g + move_cost
                
                next_node = self.get_node(next_row, next_col)
                
                if new_g < next_node.g:
                    next_node.g = new_g
                    next_node.h = self.heuristic(next_row, next_col, heuristic_type)
                    
                    if algorithm == Algorithm.GBFS:
                        next_node.f = next_node.h
                    else:
                        next_node.f = next_node.g + next_node.h
                    
                    next_node.parent = current
                    heapq.heappush(self.frontier, (next_node.f, id(next_node), next_node))
        
        self.metrics.execution_time = (time.time() - start_time) * 1000
        self.metrics.frontier_size = len(self.frontier)
        return None, self.metrics


class PathfindingGUI:
    """Tkinter GUI for the pathfinding agent"""
    
    CELL_SIZE = 25
    UPDATE_INTERVAL = 100  # ms
    
    def __init__(self, root):
        self.root = root
        self.root.title("Dynamic Pathfinding Agent")
        # start with a reasonable size but allow resizing
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)
        
        # Grid settings
        self.grid_rows = 20
        self.grid_cols = 30
        self.obstacle_density = 0.2
        
        # State
        self.env = GridEnvironment(self.grid_rows, self.grid_cols, self.obstacle_density)
        self.agent = PathfindingAgent(self.env)
        self.current_path = []
        self.frontier_nodes = set()
        self.visited_nodes = set()
        
        # Algorithm settings
        self.algorithm = Algorithm.ASTAR
        self.heuristic = Heuristic.MANHATTAN
        self.use_diagonal = True
        self.dynamic_mode = False
        self.spawn_probability = 0.05
        self.is_running = False
        self.agent_position = None
        self.animation_step = 0
        
        self.setup_ui()
        self.initialize_grid()
    
    def setup_ui(self):
        """Setup the user interface"""
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Canvas
        left_frame = ttk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        canvas_frame = ttk.LabelFrame(left_frame, text="Grid Environment", padding=5)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(
            canvas_frame,
            width=self.grid_cols * self.CELL_SIZE,
            height=self.grid_rows * self.CELL_SIZE,
            bg='white',
            cursor='crosshair'
        )
        self.canvas.pack()
        self.canvas.bind('<Button-1>', self.on_canvas_click)
        self.canvas.bind('<Motion>', self.on_canvas_motion)
        
        # Right panel - Controls
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=False, padx=(10, 0))
        
        # Grid Configuration
        config_frame = ttk.LabelFrame(right_frame, text="Grid Configuration", padding=10)
        config_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(config_frame, text="Rows:").grid(row=0, column=0, sticky=tk.W)
        self.rows_var = tk.StringVar(value=str(self.grid_rows))
        rows_spin = ttk.Spinbox(config_frame, from_=5, to=50, textvariable=self.rows_var, width=10)
        rows_spin.grid(row=0, column=1, sticky=tk.W)
        
        ttk.Label(config_frame, text="Columns:").grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        self.cols_var = tk.StringVar(value=str(self.grid_cols))
        cols_spin = ttk.Spinbox(config_frame, from_=5, to=50, textvariable=self.cols_var, width=10)
        cols_spin.grid(row=1, column=1, sticky=tk.W, pady=(5, 0))
        
        ttk.Label(config_frame, text="Obstacle Density:").grid(row=2, column=0, sticky=tk.W, pady=(5, 0))
        self.density_var = tk.DoubleVar(value=self.obstacle_density)
        density_scale = ttk.Scale(config_frame, from_=0.0, to=1.0, 
                                   variable=self.density_var, orient=tk.HORIZONTAL)
        density_scale.grid(row=2, column=1, sticky=tk.EW, pady=(5, 0))
        self.density_label = ttk.Label(config_frame, text=f"{self.obstacle_density:.0%}")
        self.density_label.grid(row=2, column=2, padx=(5, 0))
        density_scale.config(command=lambda v: self.density_label.config(text=f"{float(v):.0%}"))
        
        # Map Generation
        map_frame = ttk.LabelFrame(right_frame, text="Map Generation", padding=10)
        map_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(map_frame, text="Generate Random Map", 
                  command=self.generate_random_map).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(map_frame, text="Clear All Obstacles", 
                  command=self.clear_obstacles).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(map_frame, text="Reset Grid", 
                  command=self.reset_grid).pack(fill=tk.X)
        
        # Algorithm Selection
        algo_frame = ttk.LabelFrame(right_frame, text="Algorithm Settings", padding=10)
        algo_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(algo_frame, text="Algorithm:").pack(anchor=tk.W)
        self.algo_var = tk.StringVar(value=self.algorithm.value)
        for algo in Algorithm:
            ttk.Radiobutton(algo_frame, text=algo.value, variable=self.algo_var, 
                          value=algo.value).pack(anchor=tk.W)
        
        ttk.Label(algo_frame, text="Heuristic:").pack(anchor=tk.W, pady=(10, 0))
        self.heur_var = tk.StringVar(value=self.heuristic.value)
        for heur in Heuristic:
            ttk.Radiobutton(algo_frame, text=heur.value, variable=self.heur_var, 
                          value=heur.value).pack(anchor=tk.W)
        
        self.diagonal_var = tk.BooleanVar(value=self.use_diagonal)
        ttk.Checkbutton(algo_frame, text="Allow Diagonal Movement", 
                       variable=self.diagonal_var).pack(anchor=tk.W, pady=(10, 0))
        
        # Dynamic Mode
        dynamic_frame = ttk.LabelFrame(right_frame, text="Dynamic Mode", padding=10)
        dynamic_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.dynamic_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(dynamic_frame, text="Enable Dynamic Obstacles", 
                       variable=self.dynamic_var).pack(anchor=tk.W, pady=(0, 5))
        
        ttk.Label(dynamic_frame, text="Spawn Probability:").pack(anchor=tk.W)
        self.spawn_prob_var = tk.DoubleVar(value=self.spawn_probability)
        spawn_scale = ttk.Scale(dynamic_frame, from_=0.0, to=0.5, 
                               variable=self.spawn_prob_var, orient=tk.HORIZONTAL)
        spawn_scale.pack(fill=tk.X)
        self.spawn_label = ttk.Label(dynamic_frame, text=f"{self.spawn_probability:.1%}")
        self.spawn_label.pack(anchor=tk.E)
        spawn_scale.config(command=lambda v: self.spawn_label.config(text=f"{float(v):.1%}"))
        
        # Control Buttons
        control_frame = ttk.LabelFrame(right_frame, text="Control", padding=10)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(control_frame, text="Find Path", 
                  command=self.find_path).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(control_frame, text="Stop", 
                  command=self.stop_search).pack(fill=tk.X)
        
        # Metrics Display
        metrics_frame = ttk.LabelFrame(right_frame, text="Metrics", padding=10)
        metrics_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.metrics_text = tk.Text(metrics_frame, height=8, width=35, 
                                   state=tk.DISABLED, font=('Courier', 9))
        self.metrics_text.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(metrics_frame, orient=tk.VERTICAL, command=self.metrics_text.yview)
        self.metrics_text.config(yscrollcommand=scrollbar.set)
        
        # Color legend
        legend_frame = ttk.LabelFrame(right_frame, text="Legend", padding=10)
        legend_frame.pack(fill=tk.X, pady=(10, 0))
        
        colors = [
            ("Start", "#00AA00"),
            ("Goal", "#FF0000"),
            ("Path", "#00FF00"),
            ("Frontier", "#FFFF00"),
            ("Visited", "#0099FF"),
            ("Obstacle", "#000000"),
        ]
        
        for label, color in colors:
            color_frame = ttk.Frame(legend_frame)
            color_frame.pack(fill=tk.X, pady=(0, 3))
            
            color_box = tk.Canvas(color_frame, width=15, height=15, bg=color, 
                                 highlightthickness=0)
            color_box.pack(side=tk.LEFT, padx=(0, 5))
            
            ttk.Label(color_frame, text=label).pack(side=tk.LEFT)
    
    def initialize_grid(self):
        """Initialize the grid with start and goal"""
        self.env.set_start(1, 1)
        self.env.set_goal(self.grid_rows - 2, self.grid_cols - 2)
        self.draw_grid()
    
    def draw_grid(self):
        """Draw the grid on canvas"""
        self.canvas.delete("all")
        
        for row in range(self.grid_rows):
            for col in range(self.grid_cols):
                x1 = col * self.CELL_SIZE
                y1 = row * self.CELL_SIZE
                x2 = x1 + self.CELL_SIZE
                y2 = y1 + self.CELL_SIZE
                
                state = self.env.grid[row][col]
                
                # Determine color
                if (row, col) in self.current_path:
                    color = "#00FF00"  # Green - path
                elif (row, col) in self.visited_nodes:
                    color = "#0099FF"  # Blue - visited
                elif (row, col) in self.frontier_nodes:
                    color = "#FFFF00"  # Yellow - frontier
                elif state == NodeState.START:
                    color = "#00AA00"  # Green - start
                elif state == NodeState.GOAL:
                    color = "#FF0000"  # Red - goal
                elif state == NodeState.OBSTACLE:
                    color = "#000000"  # Black - obstacle
                else:
                    color = "#FFFFFF"  # White - empty
                
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#CCCCCC")
                
                # Draw agent position
                if (row, col) == self.agent_position:
                    self.canvas.create_oval(x1 + 5, y1 + 5, x2 - 5, y2 - 5, 
                                          fill="#FF6600", outline="#FF6600")
    
    def on_canvas_click(self, event):
        """Handle canvas clicks"""
        if self.is_running:
            return
        
        col = event.x // self.CELL_SIZE
        row = event.y // self.CELL_SIZE
        
        if 0 <= row < self.grid_rows and 0 <= col < self.grid_cols:
            # Left click - toggle obstacle, Right click - set start/goal
            if event.num == 1:
                self.env.toggle_obstacle(row, col)
                self.draw_grid()
    
    def on_canvas_motion(self, event):
        """Handle canvas motion for hover effects"""
        pass
    
    def generate_random_map(self):
        """Generate a random map"""
        self.grid_rows = int(self.rows_var.get())
        self.grid_cols = int(self.cols_var.get())
        self.obstacle_density = self.density_var.get()
        
        self.env = GridEnvironment(self.grid_rows, self.grid_cols, self.obstacle_density)
        self.agent = PathfindingAgent(self.env)
        self.initialize_grid()
        self.current_path = []
        self.visited_nodes = set()
        self.frontier_nodes = set()
        self.update_metrics()
    
    def clear_obstacles(self):
        """Clear all obstacles"""
        self.env.generate_random_map()
        self.env.grid = [[NodeState.EMPTY for _ in range(self.grid_cols)] 
                        for _ in range(self.grid_rows)]
        self.env.set_start(self.env.start[0], self.env.start[1])
        self.env.set_goal(self.env.goal[0], self.env.goal[1])
        self.draw_grid()
    
    def reset_grid(self):
        """Reset everything"""
        self.current_path = []
        self.visited_nodes = set()
        self.frontier_nodes = set()
        self.agent_position = None
        self.animation_step = 0
        self.env.clear_dynamic_obstacles()
        self.draw_grid()
        self.update_metrics()
    
    def find_path(self):
        """Find path using selected algorithm"""
        if self.is_running:
            return
        
        if not self.env.start or not self.env.goal:
            messagebox.showerror("Error", "Please set start and goal positions")
            return
        
        self.is_running = True
        self.reset_grid()
        
        # Get algorithm and heuristic from GUI
        algo = Algorithm.ASTAR if self.algo_var.get() == "A*" else Algorithm.GBFS
        heur = Heuristic(self.heur_var.get())
        diagonal = self.diagonal_var.get()
        
        # Run search
        self.current_path, metrics = self.agent.search(algo, heur, diagonal)
        
        if self.current_path:
            self.agent_position = self.current_path[0]
            self.visited_nodes = self.agent.visited.copy()
            
            if self.dynamic_var.get():
                self.animate_path_with_dynamic()
            else:
                self.draw_grid()
                self.update_metrics()
                self.is_running = False
        else:
            messagebox.showinfo("No Path", "No path found to the goal")
            self.is_running = False
            self.update_metrics()
    
    def animate_path_with_dynamic(self):
        """Animate the path with dynamic obstacles"""
        self.animation_step = 0
        self.continue_animation()
    
    def continue_animation(self):
        """Continue path animation with dynamic obstacles"""
        if not self.is_running or self.animation_step >= len(self.current_path):
            self.is_running = False
            return
        
        self.agent_position = self.current_path[self.animation_step]
        
        # Spawn dynamic obstacle
        spawn_prob = self.spawn_prob_var.get()
        new_obstacle = self.env.spawn_dynamic_obstacle(spawn_prob)
        
        # Check if obstacle blocks path
        if new_obstacle and self.animation_step < len(self.current_path) - 1:
            next_pos = self.current_path[self.animation_step + 1]
            if new_obstacle == next_pos:
                # Replan from current position
                self.env.set_start(self.agent_position[0], self.agent_position[1])
                new_path, _ = self.agent.search(
                    Algorithm(self.algo_var.get()),
                    Heuristic(self.heur_var.get()),
                    self.diagonal_var.get()
                )
                
                if new_path:
                    self.current_path = self.current_path[:self.animation_step + 1] + new_path[1:]
                    self.visited_nodes.update(self.agent.visited)
        
        self.draw_grid()
        self.animation_step += 1
        self.root.after(self.UPDATE_INTERVAL, self.continue_animation)
    
    def stop_search(self):
        """Stop the search"""
        self.is_running = False
    
    def update_metrics(self):
        """Update metrics display"""
        metrics = self.agent.metrics
        
        self.metrics_text.config(state=tk.NORMAL)
        self.metrics_text.delete(1.0, tk.END)
        
        text = f"""SEARCH METRICS
{'='*30}

Nodes Visited: {metrics.nodes_visited}
Frontier Size: {metrics.frontier_size}
Path Length: {metrics.path_length}
Path Cost: {metrics.path_cost:.2f}
Execution Time: {metrics.execution_time:.2f} ms

ALGORITHM
{'='*30}
Algorithm: {self.algo_var.get()}
Heuristic: {self.heur_var.get()}
Diagonal: {'Yes' if self.diagonal_var.get() else 'No'}
Dynamic: {'Enabled' if self.dynamic_var.get() else 'Disabled'}

GRID INFO
{'='*30}
Rows: {self.grid_rows}
Columns: {self.grid_cols}
Obstacles: {sum(1 for row in self.env.grid for cell in row if cell == NodeState.OBSTACLE)}
"""
        
        self.metrics_text.insert(1.0, text)
        self.metrics_text.config(state=tk.DISABLED)


def main():
    root = tk.Tk()
    app = PathfindingGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()