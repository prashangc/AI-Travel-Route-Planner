import json
import math
import heapq
from typing import Dict, List, Tuple
import matplotlib.pyplot as plt
import numpy as np
import folium

class Node:
    def __init__(self, id: str, name: str, coordinates: List[float], features: List[str], node_type: str):
        self.id = id
        self.name = name
        self.coordinates = coordinates  # [lat, lon]
        self.features = features
        self.type = node_type
        self.neighbors = {}  # {node_id: edge_info}

class Edge:
    def __init__(self, from_node: str, to_node: str, distance: float, time: int, 
                 road_type: str, traffic_level: str, construction: bool):
        self.from_node = from_node
        self.to_node = to_node
        self.distance = distance
        self.time = time
        self.road_type = road_type
        self.traffic_level = traffic_level
        self.construction = construction


class RuleBasedReasoning:
    def __init__(self):
        self.traffic_multipliers = {'low': 1.0, 'medium': 1.5, 'high': 2.5}
        self.road_type_multipliers = {'local': 1.0, 'highway': 0.8}  # highways usually faster
        self.construction_penalty = 5.0  # block construction roads
        self.highway_traffic_penalty = 3.0  # extra cost for traffic on highways

    def calculate_edge_cost(self, edge: Edge) -> float:
        """Calculate cost of an edge based on rules"""
        base_cost = edge.distance
        traffic_mult = self.traffic_multipliers.get(edge.traffic_level, 1.0)
        road_mult = self.road_type_multipliers.get(edge.road_type, 1.0)
        construction_penalty = self.construction_penalty if edge.construction else 0
        highway_traffic_penalty = self.highway_traffic_penalty if edge.road_type=='highway' and edge.traffic_level=='high' else 0
        return base_cost * traffic_mult * road_mult + construction_penalty + highway_traffic_penalty


class RoutePlanner:
    def __init__(self, data_file: str):
        self.nodes: Dict[str, Node] = {}
        self.edges: List[Edge] = []
        self.rules = RuleBasedReasoning()
        self.load_data(data_file)
        self.build_graph()

    def load_data(self, data_file: str):
        """Load city data from JSON file"""
        with open(data_file, 'r') as f:
            data = json.load(f)
        # Load nodes
        for node_data in data['nodes']:
            node = Node(
                id=node_data['id'],
                name=node_data['name'],
                coordinates=node_data['coordinates'],
                features=node_data['features'],
                node_type=node_data['type']
            )
            self.nodes[node.id] = node
        # Load edges
        for edge_data in data['edges']:
            edge = Edge(
                from_node=edge_data['from'],
                to_node=edge_data['to'],
                distance=edge_data['distance'],
                time=edge_data['time'],
                road_type=edge_data['road_type'],
                traffic_level=edge_data['traffic_level'],
                construction=edge_data['construction']
            )
            self.edges.append(edge)

    def build_graph(self):
        """Connect nodes with edges and calculate costs"""
        for edge in self.edges:
            if edge.from_node in self.nodes and edge.to_node in self.nodes:
                cost = self.rules.calculate_edge_cost(edge)
                self.nodes[edge.from_node].neighbors[edge.to_node] = {'edge': edge, 'cost': cost}
                self.nodes[edge.to_node].neighbors[edge.from_node] = {'edge': edge, 'cost': cost}

    def heuristic(self, node1: Node, node2: Node) -> float:
        """Euclidean distance heuristic"""
        lat1, lon1 = node1.coordinates
        lat2, lon2 = node2.coordinates
        return math.sqrt((lat2 - lat1)**2 + (lon2 - lon1)**2) * 100

    def a_star_search(self, start_id: str, goal_id: str) -> Tuple[List[str], float]:
        """A* search algorithm"""
        if start_id not in self.nodes or goal_id not in self.nodes:
            return [], float('inf')

        start_node = self.nodes[start_id]
        goal_node = self.nodes[goal_id]
        frontier = [(0, start_id)]
        heapq.heapify(frontier)
        g_score = {start_id: 0}
        f_score = {start_id: self.heuristic(start_node, goal_node)}
        came_from = {}
        visited = set()

        while frontier:
            current_f, current_id = heapq.heappop(frontier)
            if current_id in visited: continue
            visited.add(current_id)

            if current_id == goal_id:
                path = []
                current = current_id
                while current in came_from:
                    path.append(current)
                    current = came_from[current]
                path.append(start_id)
                path.reverse()
                return path, g_score[goal_id]

            current_node = self.nodes[current_id]
            for neighbor_id, neighbor_info in current_node.neighbors.items():
                if neighbor_id in visited: continue
                tentative_g = g_score[current_id] + neighbor_info['cost']
                if neighbor_id not in g_score or tentative_g < g_score[neighbor_id]:
                    came_from[neighbor_id] = current_id
                    g_score[neighbor_id] = tentative_g
                    f_score[neighbor_id] = tentative_g + self.heuristic(self.nodes[neighbor_id], goal_node)
                    heapq.heappush(frontier, (f_score[neighbor_id], neighbor_id))

        return [], float('inf')

    def get_available_places(self) -> List[Tuple[str, str]]:
        """List all nodes for user selection"""
        return [(node.id, node.name) for node in self.nodes.values()]

    def visualize_route(self, route: List[str], start_name: str, end_name: str):
        """Matplotlib visualization"""
        if not route: return
        fig, ax = plt.subplots(figsize=(12, 10))
        all_coords = np.array([node.coordinates for node in self.nodes.values()])
        min_lat, max_lat = all_coords[:, 0].min(), all_coords[:, 0].max()
        min_lon, max_lon = all_coords[:, 1].min(), all_coords[:, 1].max()
        lat_padding = (max_lat - min_lat) * 0.1
        lon_padding = (max_lon - min_lon) * 0.1
        ax.set_xlim(min_lon - lon_padding, max_lon + lon_padding)
        ax.set_ylim(min_lat - lat_padding, max_lat + lat_padding)

        # Plot edges
        for edge in self.edges:
            from_coords = self.nodes[edge.from_node].coordinates
            to_coords = self.nodes[edge.to_node].coordinates
            if edge.construction: color='red'; lw=3; ls='--'
            elif edge.road_type=='highway': color='orange' if edge.traffic_level=='high' else 'blue'; lw=2; ls='-'
            else: color='yellow' if edge.traffic_level=='high' else 'gray'; lw=1; ls='-'
            ax.plot([from_coords[1], to_coords[1]], [from_coords[0], to_coords[0]], color=color, linewidth=lw, linestyle=ls, alpha=0.7)

        # Plot nodes
        type_colors = {'commercial':'blue','cultural':'green','religious':'purple','transport':'red','residential':'orange','government':'brown'}
        for node in self.nodes.values():
            lat, lon = node.coordinates
            color = type_colors.get(node.type, 'gray')
            ax.scatter(lon, lat, c=color, s=100, alpha=0.8, edgecolors='black', linewidth=1)
            ax.annotate(node.name, (lon, lat), xytext=(5,5), textcoords='offset points', fontsize=8)

        # Highlight route
        if len(route) > 1:
            route_coords = np.array([self.nodes[n].coordinates for n in route])
            ax.plot(route_coords[:,1], route_coords[:,0], 'r-', linewidth=4, alpha=0.8, label='Optimal Route')
            ax.scatter(route_coords[0,1], route_coords[0,0], c='green', s=200, marker='s', edgecolors='black', linewidth=2, label='Start')
            ax.scatter(route_coords[-1,1], route_coords[-1,0], c='red', s=200, marker='s', edgecolors='black', linewidth=2, label='End')

        ax.legend()
        ax.set_title('', fontsize=14, fontweight='bold')
        ax.set_title(f'Route from {start_name} to {end_name}\nKathmandu City Map', fontsize=14, fontweight='bold')
        ax.set_xlabel('Longitude'); ax.set_ylabel('Latitude'); ax.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()

def visualize_route_on_map(route_ids: list, planner: RoutePlanner, start_name: str, end_name: str):
    if not route_ids: return
    start_coords = planner.nodes[route_ids[0]].coordinates
    m = folium.Map(location=start_coords, zoom_start=14, tiles='OpenStreetMap')

    for i in range(len(route_ids)-1):
        node_id, next_node_id = route_ids[i], route_ids[i+1]
        node, next_node = planner.nodes[node_id], planner.nodes[next_node_id]
        edge_info = node.neighbors[next_node_id]
        edge = edge_info['edge']
        if edge.construction: color='red'
        elif edge.road_type=='highway': color='orange' if edge.traffic_level=='high' else 'blue'
        else: color='yellow' if edge.traffic_level=='high' else 'gray'
        folium.PolyLine(
            locations=[node.coordinates, next_node.coordinates],
            color=color, weight=6, opacity=0.8,
            tooltip=f"{node.name} → {next_node.name}\nRoad: {edge.road_type}\nTraffic: {edge.traffic_level}\nConstruction: {edge.construction}"
        ).add_to(m)

    # Markers
    for i, node_id in enumerate(route_ids):
        node = planner.nodes[node_id]
        color = 'green' if i==0 else 'red' if i==len(route_ids)-1 else 'blue'
        label = f"{'Start' if i==0 else 'End' if i==len(route_ids)-1 else ''}: {node.name} ({node.type})"
        folium.Marker(location=node.coordinates, popup=label, icon=folium.Icon(color=color)).add_to(m)

    # Other nodes
    for node in planner.nodes.values():
        if node.id not in route_ids:
            folium.CircleMarker(location=node.coordinates, radius=4, color='gray', fill=True, fill_color='gray', fill_opacity=0.5, tooltip=node.name).add_to(m)

    m.save("route_map.html")
    print("✅ Interactive map saved as route_map.html")


def main():
    print("🚗 AI Route Planner with A* Algorithm")
    print("="*50)

    planner = RoutePlanner('kathmandu_places.json')
    places = planner.get_available_places()
    print("\n📍 Available Places:")
    for i, (_, name) in enumerate(places, 1): print(f"{i:2d}. {name}")

    try:
        start_choice = int(input("\nEnter number for START location: ")) - 1
        end_choice = int(input("Enter number for END location: ")) - 1
        start_id, end_id = places[start_choice][0], places[end_choice][0]
        start_name, end_name = places[start_choice][1], places[end_choice][1]

        print(f"\n🔍 Finding route from {start_name} to {end_name}...")
        route, total_cost = planner.a_star_search(start_id, end_id)
        if route:
            print("\n📍 CLI Route Result")
            path_names = [planner.nodes[node_id].name for node_id in route]
            print("Path:")
            print(" → ".join(path_names))

            print("\nStep-by-Step Route:")
            total_cost_display = 0
            total_distance_display = 0
            for i in range(len(route) - 1):
                node_id, next_node_id = route[i], route[i + 1]
                node, next_node = planner.nodes[node_id], planner.nodes[next_node_id]
                edge_info = node.neighbors[next_node_id]
                edge = edge_info['edge']

                distance = edge.distance
                road_type = edge.road_type
                traffic = edge.traffic_level
                construction = edge.construction
                cost = edge_info['cost']  

                print(f"{i+1}. {node.name} → {next_node.name}")
                print(f"   Distance: {distance:.2f} km | Road: {road_type} | "
                    f"Traffic: {traffic} | Construction: {construction} | Cost: {cost:.2f}")

                total_cost_display += cost
                total_distance_display += distance

            print("\n-------------------------------------------------")
            print(f"✅ Final Path Chosen: {' → '.join(path_names)}")
            print(f"Total Distance: {total_distance_display:.2f} km")
            print(f"Total Cost (with traffic & construction penalties): {total_cost_display:.2f}\n")
      
            visualize_route_on_map(route, planner, start_name, end_name)
            planner.visualize_route(route, start_name, end_name)
        else:
            print("❌ No route found!")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
