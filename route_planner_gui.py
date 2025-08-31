import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import webbrowser
import os
from route_planner import RoutePlanner, visualize_route_on_map
import threading

class RoutePlannerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Travel Route Planner")
        self.root.geometry("1000x700")
        self.root.configure(bg='#2c3e50')
        
        # Color scheme
        self.colors = {
            'bg_dark': '#2c3e50',
            'bg_light': '#34495e',
            'bg_white': '#ecf0f1',
            'primary': '#3498db',
            'success': '#27ae60',
            'warning': '#f39c12',
            'danger': '#e74c3c',
            'info': '#17a2b8',
            'text_light': '#ffffff',
            'text_dark': '#2c3e50',
            'border': '#bdc3c7'
        }
        
        # Road condition colors
        self.road_colors = {
            'normal': '#27ae60',      # Green - Normal traffic
            'medium_traffic': '#f39c12',  # Orange - Medium traffic
            'high_traffic': '#e74c3c',    # Red - High traffic
            'construction': '#8e44ad',    # Purple - Construction
            'highway': '#3498db',         # Blue - Highway
            'local': '#95a5a6'            # Gray - Local road
        }
        
        # Initialize route planner
        try:
            self.planner = RoutePlanner('kathmandu_places.json')
            self.places = self.planner.get_available_places()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load route planner: {str(e)}")
            self.places = []
        
        self.setup_ui()
    
    def setup_ui(self):
        # Main title with gradient effect
        title_frame = tk.Frame(self.root, bg=self.colors['bg_dark'])
        title_frame.pack(fill='x', pady=(20, 10))
        
        title_label = tk.Label(
            title_frame, 
            text="🚗 AI Travel Route Planner", 
            font=("Arial", 24, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['text_light']
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="Smart Route Planning with Real-time Traffic Analysis",
            font=("Arial", 12),
            bg=self.colors['bg_dark'],
            fg=self.colors['border']
        )
        subtitle_label.pack(pady=(5, 0))
        
        # Create main frame
        main_frame = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Left panel for inputs
        left_panel = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        left_panel.pack(side='left', fill='y', padx=(0, 15))
        
        # Start location selection
        start_frame = tk.LabelFrame(
            left_panel, 
            text="📍 Start Location", 
            font=("Arial", 12, "bold"), 
            bg=self.colors['bg_light'],
            fg=self.colors['text_light'],
            relief='flat',
            bd=2
        )
        start_frame.pack(fill='x', pady=(0, 15))
        
        self.start_var = tk.StringVar()
        start_combo = ttk.Combobox(
            start_frame, 
            textvariable=self.start_var,
            values=[f"{i+1}. {place[1]}" for i, place in enumerate(self.places)],
            state="readonly",
            width=35,
            font=("Arial", 11)
        )
        start_combo.pack(padx=15, pady=15)
        
        # End location selection
        end_frame = tk.LabelFrame(
            left_panel, 
            text="🎯 End Location", 
            font=("Arial", 12, "bold"), 
            bg=self.colors['bg_light'],
            fg=self.colors['text_light'],
            relief='flat',
            bd=2
        )
        end_frame.pack(fill='x', pady=(0, 15))
        
        self.end_var = tk.StringVar()
        end_combo = ttk.Combobox(
            end_frame, 
            textvariable=self.end_var,
            values=[f"{i+1}. {place[1]}" for i, place in enumerate(self.places)],
            state="readonly",
            width=35,
            font=("Arial", 11)
        )
        end_combo.pack(padx=15, pady=15)
        
        # Road condition legend
        legend_frame = tk.LabelFrame(
            left_panel,
            text="🛣️ Road Conditions Legend",
            font=("Arial", 12, "bold"),
            bg=self.colors['bg_light'],
            fg=self.colors['text_light'],
            relief='flat',
            bd=2
        )
        legend_frame.pack(fill='x', pady=(0, 15))
        
        # Legend items
        legend_items = [
            ("🟢 Normal Traffic", self.road_colors['normal']),
            ("🟠 Medium Traffic", self.road_colors['medium_traffic']),
            ("🔴 High Traffic", self.road_colors['high_traffic']),
            ("🟣 Construction", self.road_colors['construction']),
            ("🔵 Highway", self.road_colors['highway']),
            ("⚫ Local Road", self.road_colors['local'])
        ]
        
        for text, color in legend_items:
            item_frame = tk.Frame(legend_frame, bg=self.colors['bg_light'])
            item_frame.pack(fill='x', padx=10, pady=2)
            
            color_indicator = tk.Label(
                item_frame,
                text="●",
                font=("Arial", 16),
                bg=self.colors['bg_light'],
                fg=color
            )
            color_indicator.pack(side='left', padx=(0, 8))
            
            label = tk.Label(
                item_frame,
                text=text,
                font=("Arial", 10),
                bg=self.colors['bg_light'],
                fg=self.colors['text_light']
            )
            label.pack(side='left')
        
        # Buttons
        button_frame = tk.Frame(left_panel, bg=self.colors['bg_dark'])
        button_frame.pack(fill='x', pady=15)
        
        find_route_btn = tk.Button(
            button_frame,
            text="🔍 Find Route",
            command=self.find_route,
            bg=self.colors['primary'],
            fg='black',
            font=("Arial", 12, "bold"),
            relief='flat',
            padx=25,
            pady=12,
            cursor='hand2'
        )
        find_route_btn.pack(fill='x', pady=(0, 8))
        
        view_map_btn = tk.Button(
            button_frame,
            text="🗺️ View Map",
            command=self.view_map,
            bg=self.colors['info'],
            fg='black',
            font=("Arial", 12, "bold"),
            relief='flat',
            padx=25,
            pady=12,
            cursor='hand2'
        )
        view_map_btn.pack(fill='x', pady=(0, 8))
        
        clear_btn = tk.Button(
            button_frame,
            text="🔄 Clear",
            command=self.clear_output,
            bg=self.colors['warning'],
            fg='black',
            font=("Arial", 12, "bold"),
            relief='flat',
            padx=25,
            pady=12,
            cursor='hand2'
        )
        clear_btn.pack(fill='x')
        
        # Right panel for output
        right_panel = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        right_panel.pack(side='right', fill='both', expand=True)
        
        # Output text area
        output_frame = tk.LabelFrame(
            right_panel, 
            text="📋 Route Details", 
            font=("Arial", 12, "bold"), 
            bg=self.colors['bg_light'],
            fg=self.colors['text_light'],
            relief='flat',
            bd=2
        )
        output_frame.pack(fill='both', expand=True)
        
        self.output_text = scrolledtext.ScrolledText(
            output_frame,
            wrap=tk.WORD,
            font=("Consolas", 10),
            bg=self.colors['bg_white'],
            fg=self.colors['text_dark'],
            state='disabled',
            relief='flat',
            bd=0
        )
        self.output_text.pack(fill='both', expand=True, padx=15, pady=15)
        
        # Status bar with color indicators
        status_frame = tk.Frame(self.root, bg=self.colors['bg_light'])
        status_frame.pack(side='bottom', fill='x')
        
        # Status indicator
        self.status_indicator = tk.Label(
            status_frame,
            text="●",
            font=("Arial", 16),
            bg=self.colors['bg_light'],
            fg=self.colors['success']
        )
        self.status_indicator.pack(side='left', padx=(10, 5))
        
        # Status text
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = tk.Label(
            status_frame,
            textvariable=self.status_var,
            relief='flat',
            anchor='w',
            bg=self.colors['bg_light'],
            fg=self.colors['text_light'],
            font=("Arial", 10, "bold")
        )
        status_bar.pack(side='left', fill='x', expand=True, padx=(0, 10))
        
        # Road condition summary
        self.road_summary_frame = tk.Frame(status_frame, bg=self.colors['bg_light'])
        self.road_summary_frame.pack(side='right', padx=10)
        
        # Initialize road condition labels
        self.road_labels = {}
        self.update_road_summary()
    
    def update_road_summary(self):
        """Update road condition summary in status bar"""
        # Clear existing labels
        for widget in self.road_summary_frame.winfo_children():
            widget.destroy()
        
        # Create road condition summary
        conditions = [
            ("Normal", self.road_colors['normal']),
            ("Medium", self.road_colors['medium_traffic']),
            ("High", self.road_colors['high_traffic']),
            ("Construction", self.road_colors['construction'])
        ]
        
        for text, color in conditions:
            label = tk.Label(
                self.road_summary_frame,
                text=f"{text}: 0",
                font=("Arial", 9),
                bg=self.colors['bg_light'],
                fg=color,
                padx=5
            )
            label.pack(side='left', padx=2)
            self.road_labels[text] = label
    
    def update_status(self, message, status_type="info"):
        """Update status with color coding"""
        status_colors = {
            "info": self.colors['info'],
            "success": self.colors['success'],
            "warning": self.colors['warning'],
            "error": self.colors['danger']
        }
        
        self.status_indicator.config(fg=status_colors.get(status_type, self.colors['info']))
        self.status_var.set(message)
        self.root.update()
    
    def find_route(self):
        """Find route between selected locations"""
        if not self.start_var.get() or not self.end_var.get():
            messagebox.showwarning("Warning", "Please select both start and end locations!")
            return
        
        try:
            # Parse selections
            start_idx = int(self.start_var.get().split('.')[0]) - 1
            end_idx = int(self.end_var.get().split('.')[0]) - 1
            
            if 0 <= start_idx < len(self.places) and 0 <= end_idx < len(self.places):
                start_id = self.places[start_idx][0]
                end_id = self.places[end_idx][0]
                start_name = self.places[start_idx][1]
                end_name = self.places[end_idx][1]
                
                self.update_status(f"Finding route from {start_name} to {end_name}...", "info")
                
                # Find route using A* algorithm
                route, total_cost = self.planner.a_star_search(start_id, end_id)
                
                if route:
                    # Generate map
                    visualize_route_on_map(route, self.planner, start_name, end_name)
                    
                    # Display route details
                    self.display_route_details(route, total_cost, start_name, end_name)
                    
                    self.update_status(f"Route found! Total cost: {total_cost:.2f}", "success")
                else:
                    self.output_text.config(state='normal')
                    self.output_text.delete(1.0, tk.END)
                    self.output_text.insert(tk.END, "❌ No route found between the selected locations!")
                    self.output_text.config(state='disabled')
                    self.update_status("No route found", "error")
                    
            else:
                messagebox.showerror("Error", "Invalid selection!")
                
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
            self.update_status("Error occurred", "error")
    
    def display_route_details(self, route, total_cost, start_name, end_name):
        """Display detailed route information in the text area"""
        self.output_text.config(state='normal')
        self.output_text.delete(1.0, tk.END)
        
        # Count road conditions
        road_conditions = {"Normal": 0, "Medium": 0, "High": 0, "Construction": 0}
        
        # Header
        output = f"{'='*70}\n"
        output += f"🚗 ROUTE DETAILS\n"
        output += f"{'='*70}\n"
        output += f"📍 From: {start_name}\n"
        output += f"🎯 To: {end_name}\n"
        output += f"💰 Total Cost: {total_cost:.2f}\n"
        output += f"🛣️ Number of stops: {len(route)}\n"
        output += f"\nRoute:\n"
        output += f"{'='*70}\n\n"
        
        # Route details
        for i, node_id in enumerate(route):
            node = self.planner.nodes[node_id]
            output += f"{i+1}. {node.name} ({node.type})\n"
            
            if i < len(route) - 1:
                next_node_id = route[i + 1]
                edge_info = node.neighbors[next_node_id]
                edge = edge_info['edge']
                
                # Determine road condition and color
                if edge.construction:
                    condition = "Construction"
                    icon = "🚧"
                    road_conditions["Construction"] += 1
                elif edge.traffic_level == 'high':
                    condition = "High"
                    icon = "🔴"
                    road_conditions["High"] += 1
                elif edge.traffic_level == 'medium':
                    condition = "Medium"
                    icon = "🟠"
                    road_conditions["Medium"] += 1
                else:
                    condition = "Normal"
                    icon = "🟢"
                    road_conditions["Normal"] += 1
                
                output += f"   {icon} {edge.road_type.upper()} road\n"
                output += f"   🚦 Traffic: {edge.traffic_level}\n"
                if edge.construction:
                    output += f"   🚧 CONSTRUCTION AHEAD\n"
                output += f"   📏 Distance: {edge.distance} km\n"
                output += f"   ⏱️ Time: {edge.time} minutes\n"
                output += f"   💰 Cost: {edge_info['cost']:.2f}\n\n"
        
        # Road condition summary
        output += f"\n{'='*70}\n"
        output += f"🛣️ ROAD CONDITION SUMMARY\n"
        output += f"{'='*70}\n"
        for condition, count in road_conditions.items():
            if count > 0:
                output += f"• {condition} traffic: {count} segments\n"
        
        output += f"\n✅ Interactive map has been generated!\n"
        output += f"🗺️ Click 'View Map' to open it in your browser.\n"
        
        self.output_text.insert(tk.END, output)
        self.output_text.config(state='disabled')
        
        # Update road summary in status bar
        self.update_road_summary_display(road_conditions)
    
    def update_road_summary_display(self, conditions):
        """Update the road condition summary display"""
        for condition, count in conditions.items():
            if condition in self.road_labels:
                self.road_labels[condition].config(text=f"{condition}: {count}")
    
    def view_map(self):
        """Open the generated map in browser"""
        map_file = "route_map.html"
        if os.path.exists(map_file):
            try:
                webbrowser.open(f'file://{os.path.abspath(map_file)}')
                self.update_status("Map opened in browser", "success")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to open map: {str(e)}")
                self.update_status("Failed to open map", "error")
        else:
            messagebox.showwarning("Warning", "No map file found. Please find a route first!")
            self.update_status("No map file found", "warning")
    
    def clear_output(self):
        """Clear the output text area"""
        self.output_text.config(state='normal')
        self.output_text.delete(1.0, tk.END)
        self.output_text.config(state='disabled')
        self.start_var.set("")
        self.end_var.set("")
        self.update_status("Ready", "success")
        self.update_road_summary()

def main():
    """Main function to run the GUI"""
    root = tk.Tk()
    app = RoutePlannerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
