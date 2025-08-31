# Kathmandu Route Planner with A* Algorithm

A sophisticated route planning system for Kathmandu, Nepal that uses the A* algorithm with rule-based reasoning to find optimal routes while avoiding traffic and construction.

## Features

### 🚗 **A* Algorithm Implementation**
- Optimal pathfinding using A* search algorithm
- Heuristic-based optimization for efficient route calculation
- Bidirectional graph representation of the city

### 🧠 **Rule-Based Reasoning**
- **Traffic Avoidance**: Automatically avoids highways during high traffic
- **Construction Avoidance**: Routes around construction zones
- **Smart Cost Calculation**: Considers multiple factors:
  - Distance
  - Traffic levels (low, medium, high)
  - Road types (local, highway)
  - Construction status
  - Time penalties

### 🗺️ **Interactive Map Visualization**
- Color-coded roads based on conditions:
  - 🔵 Blue: Highway (normal traffic)
  - 🟠 Orange: Highway (high traffic)
  - ⚫ Gray: Local road (normal)
  - 🟡 Yellow: Local road (high traffic)
  - 🔴 Red: Construction zones
- Node types with different colors:
  - 🔵 Blue: Commercial areas
  - 🟢 Green: Cultural sites
  - 🟣 Purple: Religious sites
  - 🔴 Red: Transport hubs
  - 🟠 Orange: Residential areas
  - 🟤 Brown: Government areas

### 📍 **Kathmandu City Data**
- 20 major locations in Kathmandu
- Realistic coordinates and connections
- Various place types (tourist attractions, commercial, residential, etc.)

## Installation

1. **Clone or download the project files**
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Option 1: GUI Interface (Recommended)
1. **Run the GUI application:**
   ```bash
   python run_gui.py
   ```
   or
   ```bash
   python route_planner_gui.py
   ```

2. **Using the GUI:**
   - Select start location from the dropdown menu
   - Select end location from the dropdown menu
   - Click "Find Route" to calculate the optimal path
   - View detailed route information in the text area
   - Click "View Map" to open the interactive map in your browser
   - Use "Clear" to reset the interface

### Option 2: Command Line Interface
1. **Run the route planner:**
   ```bash
   python route_planner.py
   ```

2. **Select your route:**
   - Choose a start location from the numbered list
   - Choose an end location from the numbered list
   - The system will find the optimal route

3. **View results:**
   - Detailed route information with costs
   - Interactive map visualization
   - Traffic and construction warnings

## System Architecture

### Core Classes

#### `Node`
- Represents locations in the city
- Contains coordinates, features, and type information
- Stores neighbor connections

#### `Edge`
- Represents roads between locations
- Contains distance, time, road type, traffic level, and construction status

#### `RuleBasedReasoning`
- Implements traffic and construction avoidance rules
- Calculates edge costs based on multiple factors
- Applies penalties for unfavorable conditions

#### `RoutePlanner`
- Main system class
- Implements A* algorithm
- Handles data loading and visualization
- Provides user interface

### Algorithm Details

#### A* Search Algorithm
```python
def a_star_search(self, start_id: str, goal_id: str) -> Tuple[List[str], float]:
    # Priority queue for frontier
    frontier = [(0, start_id)]
    
    # Track costs and paths
    g_score = {start_id: 0}  # Actual cost from start
    f_score = {start_id: heuristic}  # Estimated total cost
    
    while frontier:
        current = get_lowest_f_score_node()
        if current == goal:
            return reconstruct_path()
        
        for neighbor in current.neighbors:
            tentative_g = g_score[current] + edge_cost
            if tentative_g < g_score[neighbor]:
                update_path_and_scores()
```

#### Rule-Based Cost Calculation
```python
def calculate_edge_cost(self, edge: Edge) -> float:
    base_cost = edge.distance
    
    # Apply traffic multiplier
    traffic_mult = self.traffic_multipliers[edge.traffic_level]
    
    # Apply road type multiplier
    road_mult = self.road_type_multipliers[edge.road_type]
    
    # Apply construction penalty
    construction_penalty = self.construction_penalty if edge.construction else 0
    
    # Apply highway traffic penalty
    highway_traffic_penalty = self.highway_traffic_penalty if highway_and_high_traffic else 0
    
    return base_cost * traffic_mult * road_mult + construction_penalty + highway_traffic_penalty
```

## Rule-Based Reasoning Logic

### Traffic Avoidance Rules
- **Low Traffic**: No penalty (multiplier: 1.0)
- **Medium Traffic**: 50% penalty (multiplier: 1.5)
- **High Traffic**: 150% penalty (multiplier: 2.5)
- **Highway + High Traffic**: Additional 3.0 penalty

### Construction Avoidance Rules
- **Construction Zones**: 5.0 penalty added to cost
- **Visual Warning**: Red dashed lines on map
- **Route Rerouting**: Automatically finds alternative paths

### Road Type Considerations
- **Local Roads**: Standard cost calculation
- **Highways**: 20% speed advantage (multiplier: 0.8) but traffic penalties apply

## Example Output

```
🚗 Kathmandu Route Planner with A* Algorithm
==================================================

📍 Available Places in Kathmandu:
----------------------------------------
 1. Thamel
 2. Kathmandu Durbar Square
 3. Pashupatinath Temple
 4. Boudhanath Stupa
 5. Swayambhunath Stupa
 6. Tribhuvan International Airport
 7. New Road
 8. Asan Tole
 9. Lazimpat
10. Baluwatar
...

==================================================
Enter the number for START location: 1
Enter the number for END location: 6

🔍 Finding route from Thamel to Tribhuvan International Airport...

============================================================
ROUTE DETAILS
============================================================
Total Cost: 8.45
Number of stops: 4

Route:
1. Thamel (commercial)
   → LOCAL road
   → Traffic: medium
   → Distance: 1.2 km
   → Time: 5 minutes
   → Cost: 1.80

2. Kathmandu Durbar Square (cultural)
   → HIGHWAY road
   → Traffic: high
   → Distance: 4.2 km
   → Time: 15 minutes
   → Cost: 6.65

3. Tribhuvan International Airport (transport)
```

## File Structure

```
route_planner/
├── route_planner.py          # Main command-line application
├── route_planner_gui.py      # GUI application
├── run_gui.py               # GUI launcher script
├── kathmandu_places.json     # City data (nodes and edges)
├── requirements.txt          # Python dependencies
└── README.md                # This file
```

## Technical Implementation

### Data Structure
- **Graph Representation**: Adjacency list with weighted edges
- **Node Features**: Coordinates, place type, features list
- **Edge Features**: Distance, time, road type, traffic, construction status

### Visualization
- **Matplotlib**: Interactive map plotting
- **Color Coding**: Road conditions and node types
- **Route Highlighting**: Optimal path with start/end markers

### Performance
- **A* Algorithm**: O(b^d) where b is branching factor, d is depth
- **Heuristic Function**: Euclidean distance for admissible heuristic
- **Memory Efficient**: Priority queue for frontier management

## Future Enhancements

1. **Real-time Traffic Data**: Integration with live traffic APIs
2. **Multiple Transportation Modes**: Walking, cycling, public transport
3. **Time-based Routing**: Consider time of day for traffic patterns
4. **Weather Conditions**: Route around weather-affected areas
5. **User Preferences**: Customizable routing preferences
6. **Mobile Application**: iOS/Android app with GPS integration

## Contributing

Feel free to contribute to this project by:
- Adding more locations to the Kathmandu dataset
- Improving the rule-based reasoning logic
- Enhancing the visualization features
- Optimizing the A* algorithm implementation

## License

This project is open source and available under the MIT License.
