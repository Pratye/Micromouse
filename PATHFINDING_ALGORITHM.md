# MicroMouse Pathfinding Algorithm Documentation

## Overview

This micromouse implementation uses a **Breadth-First Search (BFS)** algorithm for maze solving, combined with a **flood-fill exploration strategy** during the crawl phase.

---

## Algorithm Components

### 1. Maze Exploration (CRAWL Mode)

The robot starts in **CRAWL mode**, which is the exploration phase where it discovers the maze layout.

**Strategy: Greedy Wall-Following with Unvisited Cell Targeting**

```
While maze is not fully explored:
    1. Mark current cell as visited
    2. Check all 4 directions (prioritizing current orientation)
    3. If unvisited adjacent cell exists:
        → Move to that cell
    4. Else (dead end or all neighbors visited):
        → Use BFS to find shortest path to nearest unvisited cell
        → Follow that path (enroute mode)
    5. If no unvisited cells remain:
        → Maze fully explored
        → Transition to HOMING mode
```

**Implementation Details:**

- **Priority Order**: The robot checks directions relative to its current orientation:
  - Forward (orientation + 0)
  - Right (orientation + 1)
  - Backward (orientation + 2)
  - Left (orientation + 3)

- **Wall Detection**: Uses IR sensors (or ultrasonic) to detect walls in front, left, and right
- **Position Tracking**: Maintains (x, y) coordinates and orientation
- **Visited Tracking**: 2D array tracks which cells have been explored

**Code Location**: `robot/__init__.py:135-152` (`_crawl` method)

---

### 2. Pathfinding Algorithm (BFS)

When the robot needs to navigate to a specific target (either an unvisited cell or the goal), it uses **Breadth-First Search (BFS)**.

**Algorithm: Breadth-First Search (BFS)**

BFS is optimal for unweighted graphs (mazes) because it:
- Guarantees shortest path
- Explores all cells at distance `d` before exploring cells at distance `d+1`
- Has time complexity O(V + E) where V = cells, E = connections

**Pseudocode:**

```
BFS(start_position, target_positions):
    queue = [start_position]
    parents = {start_position: None}

    while queue is not empty:
        current = queue.pop_front()

        if current in target_positions:
            return reconstruct_path(parents, current)

        for each neighbor of current:
            if no wall between current and neighbor:
                if neighbor not visited:
                    queue.append(neighbor)
                    parents[neighbor] = current

    return path_not_found
```

**Implementation Details:**

The maze is represented as two separate arrays:
- `_h_walls`: Horizontal walls between cells (size: [maze_width × (maze_height-1)])
- `_v_walls`: Vertical walls between cells (size: [(maze_width-1) × maze_height])

**Code Location**: `maze/__init__.py:67-119` (`_solve` and `solvePath` methods)

---

### 3. Path Reconstruction

After BFS finds a path, it's reconstructed as a dictionary mapping:
```
current_cell → next_cell
```

This allows the robot to look up "where to go next" from any position along the path.

**Code Location**: `maze/__init__.py:107-119` (`solvePath` method)

---

### 4. Path Following (ENROUTE Mode)

When the robot has a computed path, it enters **enroute mode**:

```
While not at destination:
    1. Look up next cell from current position in path dictionary
    2. Calculate direction to next cell
    3. Move in that direction (with gyroscope correction)
    4. Update position
```

**Code Location**: `robot/__init__.py:296-301` (`_enroute` method)

---

## State Machine

The robot operates in 4 main states:

### States:

1. **CRAWL (0)**: Initial exploration of unknown maze
   - Greedily explores unvisited cells
   - Builds internal maze map

2. **HOMING (1)**: Return to start position
   - Computes shortest path to (0, 0)
   - Transitions to DASH after reaching home

3. **DASH (2)**: Fast run to goal
   - Uses complete maze knowledge
   - Computes optimal path to goal positions
   - Can use higher speeds (encoder feedback for accuracy)

4. **DASH_BACK (3)**: Return from goal to start
   - Similar to HOMING
   - Demonstrates repeatability

---

## Hardware Improvements for Better Pathfinding

### 1. MPU6050 Gyroscope Integration

**Problem Solved**: Drift and inaccurate turns caused position errors

**Solution**:
- Continuously track heading using gyroscope
- Apply PID correction during straight-line movement
- Correct deviations in real-time

**Heading Correction Formula:**
```python
heading_error = target_heading - current_heading
correction_pwm = Kp × heading_error

left_motor_pwm = base_pwm - correction
right_motor_pwm = base_pwm - correction
```

**Benefits**:
- Maintains straight-line travel after turns
- Reduces cumulative position error
- More accurate maze mapping

**Code Location**: `robot/__init__.py:204-272` (`_move` method)

---

### 2. Encoder Feedback

**Problem Solved**: Distance measurement errors accumulate over time

**Solution**:
- Count encoder pulses during movement
- Stop precisely when target distance reached
- Compensate for wheel slip

**Distance Control:**
```python
target_counts = distance_cm × counts_per_cm

while current_counts < target_counts:
    move_forward()
    current_counts = read_encoders()

stop_motors()
```

**Benefits**:
- Precise cell-to-cell movement
- Reduces position estimation drift
- Enables accurate DASH mode at higher speeds

**Code Location**: `drivers/motor.py:178-229`

---

### 3. IR Sensors for Wall Detection

**Problem Solved**: Ultrasonic sensors can be slow and less reliable

**Solution**:
- Use 3 digital IR sensors (front, left, right)
- Faster response time
- Binary detection (wall/no wall)

**Benefits**:
- Quicker decision making
- More compact sensor arrangement
- Reliable wall detection in maze environment

**Code Location**: `drivers/ir_sensor.py`

---

## Algorithm Improvements

### Current Implementation Analysis

**Strengths:**
- ✅ BFS provides optimal shortest path
- ✅ Flood-fill exploration is systematic
- ✅ Handles multiple goal positions
- ✅ Returns complete path as dictionary for easy lookup

**Areas for Improvement:**

### 1. Modified Flood-Fill Algorithm

**Current**: Greedy exploration prioritizes current orientation

**Improvement**: Implement true flood-fill with distance tracking:

```python
# Assign distance value to each cell from goal
def flood_fill_distances(maze, goals):
    distances = initialize_to_infinity()
    queue = goals

    for goal in goals:
        distances[goal] = 0

    while queue:
        current = queue.pop(0)
        current_dist = distances[current]

        for neighbor in get_neighbors(current):
            if distances[neighbor] > current_dist + 1:
                distances[neighbor] = current_dist + 1
                queue.append(neighbor)

    return distances

# During exploration, always move to neighbor with lowest distance
def choose_next_cell(current, neighbors, distances):
    return min(neighbors, key=lambda n: distances[n])
```

**Benefits**:
- Always moves toward goal (even during exploration)
- Reduces exploration time
- More efficient pathfinding

### 2. A* Search for Faster Pathfinding

**Current**: BFS explores all cells at each distance level

**Improvement**: Use A* with Manhattan distance heuristic:

```python
def a_star(start, goal):
    open_set = PriorityQueue()
    open_set.put((0, start))

    g_score = {start: 0}
    f_score = {start: manhattan_distance(start, goal)}

    while open_set:
        current = open_set.get()[1]

        if current == goal:
            return reconstruct_path(current)

        for neighbor in get_neighbors(current):
            tentative_g = g_score[current] + 1

            if tentative_g < g_score.get(neighbor, infinity):
                g_score[neighbor] = tentative_g
                f_score[neighbor] = tentative_g + manhattan_distance(neighbor, goal)
                open_set.put((f_score[neighbor], neighbor))
```

**Benefits**:
- Faster pathfinding (explores fewer cells)
- Still optimal for unweighted mazes
- Better for DASH mode calculations

### 3. Path Smoothing for DASH Mode

**Current**: Turns 90° at every cell

**Improvement**: Detect straight segments and diagonal opportunities:

```python
def smooth_path(path):
    smoothed = []
    i = 0

    while i < len(path):
        current = path[i]

        # Look ahead for straight segments
        j = i + 1
        while j < len(path) and is_same_direction(path[i:j+1]):
            j += 1

        # Add waypoint at end of straight segment
        smoothed.append(path[j-1])
        i = j

    return smoothed
```

**Benefits**:
- Reduces number of turns in DASH mode
- Allows higher speeds on straight sections
- Faster completion time

---

## Calibration Parameters

### Critical Values to Tune:

1. **Encoder Calibration**
   - `encoder_counts_per_cm`: Pulses per centimeter of travel
   - `encoder_counts_per_degree`: Pulses per degree of rotation
   - **Location**: `robot/__init__.py:51-52`

2. **Gyroscope PID Gains**
   - `kp`: Proportional gain for heading correction (currently 50.0)
   - `ki`: Integral gain (currently 0.0)
   - `kd`: Derivative gain (currently 0.1)
   - **Location**: `drivers/mpu6050.py:152-154`

3. **Motor Drift Compensation**
   - `L_MOTOR_DRIFT`: Left motor power multiplier
   - `R_MOTOR_DRIFT`: Right motor power multiplier
   - **Location**: `config/__init__.py:13-14`

4. **Speed Settings**
   - `CRAWL_PWM`: PWM for exploration (currently 30,000)
   - `ROT_PWM`: PWM for rotation (currently 30,000)
   - `CRAWL_VEL`: Linear velocity in cm/s (currently 83)
   - **Location**: `config/__init__.py:6-10`

---

## Testing Recommendations

### 1. Encoder Calibration Test
```python
# Move forward known distance, count encoder pulses
def calibrate_encoders():
    motors.reset_encoders()
    motors.move_distance(CRAWL_PWM, 100, estimated_counts_per_cm)
    actual_counts = motors.get_encoder_counts()

    # Manually measure actual distance traveled
    actual_distance = measure_with_ruler()

    counts_per_cm = actual_counts / actual_distance
    print(f"Counts per cm: {counts_per_cm}")
```

### 2. Gyroscope Heading Test
```python
# Verify heading accuracy after multiple turns
def test_heading_accuracy():
    mpu.reset_heading()

    for i in range(4):
        rotate_90_degrees()
        time.sleep(1)
        heading = mpu.get_heading()
        expected = (i + 1) * 90
        error = abs(heading - expected)
        print(f"Turn {i+1}: Expected {expected}°, Got {heading:.1f}°, Error: {error:.1f}°")
```

### 3. Straight-Line Accuracy Test
```python
# Test straight-line movement with correction
def test_straight_movement():
    mpu.reset_heading()
    mpu.calibrate()

    start_pos = get_position()
    move_forward_with_correction(distance_cm=100)
    end_pos = get_position()

    lateral_deviation = calculate_deviation(start_pos, end_pos)
    print(f"Lateral deviation: {lateral_deviation:.2f} cm")
```

---

## Competition Strategy

### Optimal Run Sequence:

1. **CRAWL (Exploration)**
   - Map entire maze
   - Use moderate speed for accuracy
   - Build complete wall map

2. **HOMING**
   - Return to start using optimal path
   - Verify path consistency

3. **DASH (Speed Run)**
   - Use maximum safe speed
   - Rely on encoder feedback for accuracy
   - Execute pre-computed optimal path
   - Minimize turns with path smoothing

### Time Optimization:

- **CRAWL phase**: ~60-80% of total time (focus on accuracy)
- **DASH phase**: ~20-40% of total time (focus on speed)
- **Typical improvement**: DASH can be 2-3× faster than CRAWL

---

## Summary

Your micromouse now uses:
- **BFS algorithm** for optimal pathfinding
- **Flood-fill exploration** for maze discovery
- **MPU6050 gyroscope** for heading correction and straight-line movement
- **Encoder feedback** for precise distance control
- **IR sensors** for fast wall detection

The pathfinding algorithm is solid and optimal for maze solving. The main improvements come from:
1. Better hardware integration (gyroscope + encoders)
2. Real-time path correction
3. Precise movement control
4. Optional algorithm enhancements (flood-fill distances, A*, path smoothing)

Good luck with your competition! 🏆
