*This project has been created as part of the 42 curriculum by pride-ol.*

## Description

**Fly-in** is a drone routing and simulation system built in Python. The main goal of the project is to move a group of drones from a starting hub to a target end hub across a network of connected zones in the fewest turns possible.

During the simulation, the program handles:
- **Zone capacities:** Limits on how many drones can be in a zone at the same time.
- **Connection limits:** Limits on how many drones can use a path between two zones at once.
- **Zone types:** Different movement rules and turn costs (`normal`, `priority`, `restricted`, and `blocked`).
- **Simultaneous movement:** All drones evaluate their moves at the same time per turn without deadlocks or collisions.

---

## Instructions

### Installation
1. Clone the repository and go into the project folder:
   ```bash
   git clone <repo-url>
   cd <repo-folder>
   ```
2. Install the required dependencies (such as `flake8` and `mypy` for code checking) using the Makefile:
   ```bash
   make install
   ```

### Execution
To run the simulation and open the interactive map selector menu:
```bash
make run
```
You can also run the script directly with optional flags:
```bash
python3 src/main.py --details
```

### Other Makefile Commands
- `make debug` — Runs the program using Python's built-in debugger (`pdb`).
- `make lint` — Runs `flake8` and `mypy` to check code style and type safety.
- `make clean` — Removes temporary cache folders (`__pycache__`, `.mypy_cache`).

---

## Example Input & Output

### Example Input (`maps/example.txt`)
```text
nb_drones: 2
start_hub: hub 0 0 [color=green]
end_hub: goal 10 10 [color=yellow]
hub: corridorA 4 3 [zone=priority color=cyan max_drones=2]
hub: tunnelB 7 4 [zone=normal color=blue]
connection: hub-corridorA
connection: corridorA-tunnelB [max_link_capacity=2]
connection: tunnelB-goal
```

### Expected Output
```text
Running Simulation...

Turn  1 │ D1➔corridorA D2➔corridorA
Turn  2 │ D1➔tunnelB
Turn  3 │ D1➔goal D2➔tunnelB
Turn  4 │ D2➔goal

All drones delivered successfully!
```

---

## Algorithm & Implementation Strategy

- **Custom Dijkstra Pathfinding:** Instead of using external graph libraries, the project uses a custom Dijkstra algorithm built with Python's `heapq` module. It calculates the lowest-cost path by assigning weights to different zone types (prioritizing `priority` zones and avoiding `blocked` zones).
- **Dynamic Rerouting & Capacity Checks:** Before each turn, the simulation tracks current drone locations and zone capacities. If a zone reaches its `max_drones` limit, remaining drones dynamically recalculate an alternative path around the full zone or wait safely until space frees up.
- **Object-Oriented Design:** The codebase is separated into clean classes: `MapParser` (validates and reads map files), `PathFinder` (handles graph building and shortest-path calculations), `Simulation` (manages turn-by-turn state), and `Drone` (tracks individual drone paths and delivery status).

---

## Visual Representation

To make the simulation easy to read and debug in the terminal:
- **Color-Coded Zones:** Zones use ANSI color codes based on the `[color=...]` metadata in the map file, making it easy to follow where each drone is flying.
- **Turn-by-Turn Logs:** Each turn displays clear, formatted movement tags (e.g., `D1➔corridorA`) so you can verify that capacity rules and simultaneous movements are working properly.
- **Configuration Details (`--details`):** An optional CLI flag prints a summary of the parsed map (number of drones, start/end hubs, and total zones) before the simulation begins.

---

## Resources

- **Python Documentation:** Official docs for [`heapq`](https://docs.python.org/3/library/heapq.html), [`pathlib`](https://docs.python.org/3/library/pathlib.html) and [`argparse`](https://docs.python.org/3/library/argparse.html).
- **Pathfinding Concepts:** Dijkstra's Shortest Path Algorithm and priority queue implementations [`Geeks for geeks`](https://www.geeksforgeeks.org/dsa/dijkstras-shortest-path-algorithm-greedy-algo-7/), [`w3schools`](https://www.w3schools.com/dsa/dsa_algo_graphs_dijkstra.php).
- **AI Usage:**  AI was used during development as a learning and productivity aid to clarify complex programming concepts, generate illustrative code examples, structure documentation, and troubleshoot mypy and flake8 linting errors.