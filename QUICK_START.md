# Quick Start Guide: Dynamic Pathfinding Agent

## Installation & First Run (2 minutes)

### Step 1: Verify Python
```bash
python3 --version  # Should show 3.7 or higher
```

### Step 2: Run the Application
```bash
python3 pathfinding_agent.py
```

A window should appear with a grid and controls panel.

---

## Your First Pathfinding (5 minutes)

### Scenario 1: Basic A* Search

1. **Start the app** - Default grid is 20×30 with start at (1,1) and goal at (18,28)

2. **Generate obstacles**
   - Set "Obstacle Density" to 20%
   - Click "Generate Random Map"
   - Observe black cells appearing randomly

3. **Run A* Search**
   - Algorithm: Select "A*" ✓
   - Heuristic: Select "Manhattan" ✓
   - Diagonal: Check "Allow Diagonal Movement" ✓
   - Click "Find Path"

4. **Observe Results**
   - Green cells appear showing the optimal path
   - Blue cells show explored nodes
   - Yellow cells show frontier nodes
   - Metrics panel displays: Nodes Visited, Path Cost, Execution Time

---

## Example Scenarios

### Scenario 2: Comparing Algorithms

**Objective:** See the difference between A* and Greedy Best-First

1. **Generate a 15×25 grid with 25% obstacles**
   - Set Rows: 15
   - Set Columns: 25
   - Set Obstacle Density: 0.25
   - Click "Generate Random Map"

2. **Run A* Manhattan**
   - Select "A*" algorithm
   - Select "Manhattan" heuristic
   - Click "Find Path"
   - **Record**: Nodes Visited, Execution Time

3. **Reset and Run GBFS**
   - Click "Reset Grid" (keeps obstacles)
   - Select "Greedy Best-First" algorithm
   - Click "Find Path"
   - **Record**: Nodes Visited, Execution Time
   - **Compare**: Which explored fewer nodes? Which was faster?

**Expected Results:**
- A* visits fewer nodes but takes similar time
- GBFS is faster but may not find optimal path
- A* path length ≤ GBFS path length

---

### Scenario 3: Heuristic Comparison

**Objective:** Understand how heuristics affect search efficiency

1. **Create a 20×20 grid with 15% obstacles**

2. **Run each heuristic with A* (record metrics):**

   **Manhattan Distance:**
   - Select "Manhattan" heuristic
   - Click "Find Path"
   - Note nodes visited and path cost

   **Euclidean Distance:**
   - Click "Reset Grid"
   - Select "Euclidean" heuristic
   - Click "Find Path"
   - Note nodes visited and path cost

   **Chebyshev Distance:**
   - Click "Reset Grid"
   - Select "Chebyshev" heuristic
   - Click "Find Path"
   - Note nodes visited and path cost

   **Diagonal Distance:**
   - Click "Reset Grid"
   - Select "Diagonal" heuristic
   - Allow Diagonal Movement ✓
   - Click "Find Path"
   - Note nodes visited and path cost

**Expected Results:**
- All should find optimal paths
- Different number of nodes explored
- Diagonal typically explores fewer nodes with diagonal movement

---

### Scenario 4: Obstacle Density Impact

**Objective:** See how obstacle density affects pathfinding difficulty

1. **Test with different obstacle densities:**

   **5% Obstacles (Easy):**
   - Set Obstacle Density: 0.05
   - Generate Random Map
   - Find Path with A* Manhattan
   - Record nodes visited

   **20% Obstacles (Medium):**
   - Set Obstacle Density: 0.20
   - Generate Random Map
   - Find Path with A* Manhattan
   - Record nodes visited

   **40% Obstacles (Hard):**
   - Set Obstacle Density: 0.40
   - Generate Random Map
   - Find Path with A* Manhattan
   - Record nodes visited

**Expected Results:**
- Higher density → More nodes visited
- Higher density → Longer paths
- At some point, no path exists

---

### Scenario 5: Dynamic Obstacles (Real-World Simulation)

**Objective:** Watch the agent navigate with unpredictable obstacles

1. **Setup Dynamic Mode**
   - Set grid to 15×20
   - Set Obstacle Density: 0.15
   - Generate Random Map
   - Enable "Dynamic Obstacles" ✓
   - Set Spawn Probability: 0.15 (15%)

2. **Run the Search**
   - Select A* Manhattan algorithm
   - Click "Find Path"
   - Watch the agent move along the path
   - Observe new obstacles appearing
   - Watch automatic replanning occur when needed

3. **Observe Behavior**
   - When does the agent replan?
   - Does it always find an alternative path?
   - What happens when surrounded?

**Advanced:** Try different spawn probabilities:
- 0.05: Rare spawns (1 in 20 steps)
- 0.15: Occasional spawns (1 in 7 steps)
- 0.30: Frequent spawns (1 in 3 steps)

---

### Scenario 6: Custom Obstacle Layout

**Objective:** Create a custom maze and solve it

1. **Clear all obstacles**
   - Click "Clear All Obstacles"

2. **Manually draw a maze**
   - Left-click on grid cells to place obstacles
   - Create a winding path from top-left to bottom-right
   - Example patterns:
     - Spiral maze
     - Long corridor with dead ends
     - Zigzag pattern

3. **Solve your maze**
   - Algorithm: A*
   - Heuristic: Manhattan
   - Click "Find Path"
   - Observe the optimal solution to your custom maze

**Challenge Ideas:**
- Create the hardest maze possible (without blocking all paths)
- Create a maze with multiple solution paths
- Create a maze that tricks greedy algorithms

---

## Interpretation Guide

### Understanding Metrics

**Nodes Visited:**
- Lower is better
- Represents search efficiency
- A* typically < GBFS for same grid
- Affected by grid size and obstacle density

**Path Cost:**
- Represents total distance traveled
- Always optimal for A*
- May be suboptimal for GBFS
- 1.0 = one cell, 1.414 = one diagonal cell

**Path Length:**
- Number of steps (cells in path)
- Includes start and goal
- For Manhattan distance, roughly grid distance

**Execution Time:**
- Time to find solution (milliseconds)
- Includes frontier management and heuristic calculations
- Very fast for small grids (<5ms typical)

**Frontier Size:**
- Number of nodes in priority queue at end
- Indicates how much search space remained
- Smaller frontier = more efficient heuristic

### Color Legend Quick Reference

| Color | Meaning |
|-------|---------|
| 🟢 Dark Green | Start position |
| 🔴 Red | Goal position |
| 🟢 Bright Green | Optimal path |
| 🔵 Blue | Explored/visited nodes |
| 🟡 Yellow | Frontier (open set) |
| ⚫ Black | Obstacle/wall |
| 🟠 Orange Circle | Agent position (dynamic mode) |
| ⚪ White | Empty cell |

---

## Common Questions

**Q: Why does A* explore fewer nodes than GBFS?**
A: A* considers both the distance traveled (g) and remaining distance (h), making smarter decisions. GBFS only looks at remaining distance.

**Q: Can I change the start/goal positions?**
A: Click "Reset Grid" to clear visualization, then manually set new obstacles. Start/goal are protected but you can set them programmatically by editing the code.

**Q: What if no path exists?**
A: You'll see "No path found" message. This happens when obstacles completely block the route.

**Q: Why is diagonal movement sometimes slower?**
A: It's not slower, but it explores different nodes. Diagonal movement increases neighborhood size, potentially exploring more nodes despite shorter path.

**Q: Can I save my custom grid?**
A: Currently, grids aren't saved automatically. For now, take screenshots or manually recreate patterns.

---

## Tips & Tricks

### For Best Results:

1. **Use Manhattan distance** for standard grid pathfinding
2. **Enable diagonal movement** when you want more natural paths
3. **Start with 20% obstacles** to see good algorithm behavior
4. **Use A* for optimal paths**, GBFS for speed
5. **Test multiple heuristics** to understand their differences

### Performance Tips:

- **Larger grids** (30×40): Use GBFS for faster execution
- **High obstacle density** (>30%): Path length increases dramatically
- **Dynamic mode**: Keep spawn probability < 0.20 for stability

### Learning Tips:

1. Start with small grids (10×10) to see algorithm step-by-step
2. Use consistent settings to isolate variables
3. Create custom mazes to test edge cases
4. Compare algorithm metrics side-by-side

---

## Experiment Ideas

### Experiment 1: Heuristic Admissibility
**Hypothesis:** Different heuristics maintain different ratios of expanded nodes
- Test each heuristic on 5 different random grids
- Record average nodes visited
- Which heuristic expands the fewest?

### Experiment 2: Grid Size Scalability
**Hypothesis:** Larger grids require exponentially more nodes to visit
- Test grids from 10×10 to 50×50
- Keep obstacle density constant (20%)
- Plot execution time vs grid size

### Experiment 3: Obstacle Density Sweet Spot
**Hypothesis:** There's a critical density where pathfinding becomes hardest
- Test densities from 0% to 90% in 10% increments
- Keep grid size constant (25×25)
- Plot nodes visited vs obstacle density
- Find the peak difficulty

### Experiment 4: Dynamic Mode Robustness
**Hypothesis:** Higher spawn rates cause more replanning
- Run dynamic mode with different spawn probabilities
- Count replanning events
- Compare success rates

---

## Next Steps

After mastering these scenarios:

1. **Modify the code** to add your own heuristics
2. **Implement new algorithms** (Bidirectional A*, JPS)
3. **Add terrain costs** (swamps, hills)
4. **Create a game** using pathfinding for AI
5. **Benchmark on real datasets** (game maps, robot navigation)

---

## Troubleshooting Common Issues

| Problem | Solution |
|---------|----------|
| No path found in empty grid | Ensure start/goal are set (usually automatic) |
| Very slow on large grids | Reduce grid size or disable dynamic mode |
| Tkinter window won't open | Install tkinter: `sudo apt-get install python3-tk` |
| Results look random | Try multiple runs - random obstacles vary |
| Path looks suboptimal | Make sure you're using A*, not GBFS |

---

## Resources

- **A* Pathfinding**: https://en.wikipedia.org/wiki/A*_search_algorithm
- **Heuristic Functions**: Understanding admissibility and consistency
- **Game AI**: Implementing pathfinding in games
- **Robotics Navigation**: Real-world pathfinding applications

---

**Happy pathfinding! 🗺️** 

Start with Scenario 1, then work through others at your own pace. Each scenario teaches different concepts about pathfinding algorithms.
