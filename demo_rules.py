#!/usr/bin/env python3
"""
Demo script showing rule-based reasoning for traffic and construction avoidance
"""

from route_planner import RoutePlanner, RuleBasedReasoning, Edge

def demo_rule_based_reasoning():
    """Demonstrate how rule-based reasoning affects route costs"""
    print("🧠 Rule-Based Reasoning Demo")
    print("=" * 50)
    
    # Initialize rule-based reasoning
    rules = RuleBasedReasoning()
    
    # Create sample edges to demonstrate cost calculation
    edges = [
        Edge("A", "B", 2.0, 5, "local", "low", False),
        Edge("B", "C", 2.0, 5, "local", "high", False),
        Edge("C", "D", 2.0, 5, "highway", "low", False),
        Edge("D", "E", 2.0, 5, "highway", "high", False),
        Edge("E", "F", 2.0, 5, "local", "medium", True),
    ]
    
    print("📊 Cost Analysis for Different Road Conditions:")
    print("-" * 50)
    
    for i, edge in enumerate(edges, 1):
        cost = rules.calculate_edge_cost(edge)
        
        print(f"Edge {i}: {edge.from_node} → {edge.to_node}")
        print(f"   Distance: {edge.distance} km")
        print(f"   Road Type: {edge.road_type}")
        print(f"   Traffic: {edge.traffic_level}")
        print(f"   Construction: {'Yes' if edge.construction else 'No'}")
        print(f"   Base Cost: {edge.distance}")
        print(f"   Final Cost: {cost:.2f}")
        
        # Explain the reasoning
        if edge.road_type == "highway" and edge.traffic_level == "high":
            print(f"   💡 Highway with high traffic: Extra penalty applied!")
        if edge.construction:
            print(f"   ⚠️  Construction zone: Heavy penalty applied!")
        print()

def demo_route_comparison():
    """Compare routes with and without rule-based reasoning"""
    print("\n🔄 Route Comparison Demo")
    print("=" * 50)
    
    planner = RoutePlanner('kathmandu_places.json')
    
    # Test a route that should avoid construction
    print("🔍 Route from Durbar Square to Patan Durbar Square:")
    print("(This route should avoid the construction zone)")
    
    route, cost = planner.a_star_search("durbar_square", "patan_durbar")
    
    if route:
        print(f"✅ Optimal route found with cost: {cost:.2f}")
        print("Route path:")
        for i, node_id in enumerate(route):
            node = planner.nodes[node_id]
            print(f"  {i+1}. {node.name}")
        
        # Check if route avoids construction
        construction_avoided = True
        for i in range(len(route) - 1):
            current_id = route[i]
            next_id = route[i + 1]
            edge_info = planner.nodes[current_id].neighbors[next_id]
            if edge_info['edge'].construction:
                construction_avoided = False
                break
        
        if construction_avoided:
            print("✅ Route successfully avoids construction zones!")
        else:
            print("⚠️  Route passes through construction zones")
    
    print("\n🎯 Rule-Based Reasoning Summary:")
    print("-" * 30)
    print("• High traffic on highways: +3.0 penalty")
    print("• Construction zones: +5.0 penalty")
    print("• Traffic multipliers: Low(1.0), Medium(1.5), High(2.5)")
    print("• Highway speed advantage: 0.8 multiplier")

if __name__ == "__main__":
    demo_rule_based_reasoning()
    demo_route_comparison()
