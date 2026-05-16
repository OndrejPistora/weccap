#!/usr/bin/env python3
"""
Interactive CLI for world simulation with commands to manipulate nodes, objects, and animations.
"""

import argparse
import cmd
import sys
import time
from typing import Dict, Any, List, Optional
import yaml
from Node3D import Node3D, World3D, Cube, Camera3D, Tx, Ty, Tz, Rx, Ry, Rz, T, R, TR
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import threading
import queue
import numpy as np
import pytransform3d.transformations as pytr

class WorldCLI(cmd.Cmd):
    intro = 'Welcome to the World Simulation CLI. Type help or ? to list commands.\n'
    prompt = '(world) '
    
    def __init__(self, config_path: str = None):
        super().__init__()
        self.world = World3D()
        self.node_by_name: Dict[str, Node3D] = {"root": self.world}
        self.initial_transforms: Dict[str, np.ndarray] = {}  # Store initial transforms
        self.cubes: List[Cube] = []
        self.cameras: List[Camera3D] = []
        self.animation_running = False
        self.animation_paused = False
        self.animation_thread = None
        self.command_queue = queue.Queue()
        
        # Try to setup matplotlib, but don't fail if it doesn't work
        self.matplotlib_available = False
        try:
            # Setup matplotlib FIRST (before loading config)
            self.fig = plt.figure(figsize=(15, 9))
            self.ax = self.fig.add_subplot(221, projection="3d")
            plt.ion()
            
            # Set initial plot limits
            self.ax.set_xlim([-1, 9])
            self.ax.set_ylim([-6, 2])
            self.ax.set_zlim([0, 3])
            self.ax.set_aspect("equal", adjustable="box")
            self.ax.set_xlabel("X")
            self.ax.set_ylabel("Y")
            self.ax.set_zlabel("Z")
            
            self.matplotlib_available = True
            print("✓ 3D visualization enabled")
        except Exception as e:
            print(f"⚠ 3D visualization disabled: {e}")
            print("  CLI will work in terminal-only mode")
        
        # Load initial config if provided (AFTER matplotlib is set up)
        if config_path:
            self.load_config(config_path)
        
        # Update display if matplotlib is available
        if self.matplotlib_available:
            self.update_display()
    
    def load_config(self, config_path: str):
        """Load world configuration from YAML file."""
        try:
            with open(config_path, 'r') as f:
                cfg = yaml.safe_load(f)
            
            # Load nodes and objects
            node_defs = cfg.get("nodes", {})
            if isinstance(node_defs, dict):
                self._build_from_config(node_defs, self.world)
            
            # Load cameras
            camera_defaults = cfg.get("cameras", {}).get("defaults", {})
            default_hfov = float(camera_defaults.get("hfov_deg", 60))
            default_aspect = float(camera_defaults.get("aspect", 4/3))
            
            # Load individual cameras
            camera_list = cfg.get("cameras", {}).get("list", [])
            if not camera_list:
                # Fallback to old format for backward compatibility
                camera_list = cfg.get("cameras", [])
                if isinstance(camera_list, list):
                    # Old format - no defaults
                    default_hfov = 60
                    default_aspect = 4/3
            
            for c in camera_list:
                # Use defaults unless overridden
                hfov = float(c.get("hfov_deg", default_hfov))
                
                # Handle aspect ratio - could be a fraction string like "16/9"
                aspect_raw = c.get("aspect", default_aspect)
                if isinstance(aspect_raw, str) and "/" in aspect_raw:
                    # Convert fraction string to float (e.g., "16/9" -> 1.777...)
                    try:
                        num, denom = aspect_raw.split("/")
                        aspect = float(num) / float(denom)
                    except (ValueError, ZeroDivisionError):
                        print(f"Warning: Invalid aspect ratio '{aspect_raw}', using default {default_aspect}")
                        aspect = default_aspect
                else:
                    aspect = float(aspect_raw)
                
                cam = Camera3D(self.world, hfov=hfov, aspect=aspect)
                tr = c.get("transform", {})
                self._apply_transform_from_config(cam, tr)
                self.cameras.append(cam)
            
            print(f"Loaded config from {config_path}")
            if self.matplotlib_available:
                self.update_display()
            else:
                print("✓ World loaded successfully (terminal mode)")
            
        except Exception as e:
            print(f"Error loading config: {e}")
    
    def _build_from_config(self, node_def: Dict[str, Any], parent: Node3D):
        """Recursively build nodes from config."""
        # Create objects attached to this node
        for obj in node_def.get("objects", []):
            if obj.get("type") == "cube":
                size = float(obj.get("size", 1.0))
                cube = Cube(parent, size)
                self.cubes.append(cube)
        
        # Apply initial transform
        initial_transform = node_def.get("initial_transform", {})
        if initial_transform:
            self._apply_transform_from_config(parent, initial_transform)
            # Store the initial transform for this node
            if hasattr(parent, 'name') and parent.name:
                self.initial_transforms[parent.name] = parent.transform.copy()
        
        # Build children recursively
        for child_def in node_def.get("children", []):
            name = child_def.get("name")
            if name:
                child = Node3D(parent)
                child.name = name  # Set name attribute for later reference
                self.node_by_name[name] = child
                self._build_from_config(child_def, child)
    
    def _apply_transform_from_config(self, node: Node3D, transform: Dict[str, Any]):
        """Apply transform from config to node."""
        if "translate" in transform:
            x, y, z = transform["translate"]
            node.apply_transform(T(x, y, z))
        if "rotate_euler_deg" in transform:
            rx, ry, rz = transform["rotate_euler_deg"]
            node.apply_transform(R(rx, ry, rz))
        if "tr_euler_deg" in transform:
            x, y, z, rx, ry, rz = transform["tr_euler_deg"]
            node.apply_transform(TR(x, y, z, rx, ry, rz))
    
    def update_display(self):
        """Update the matplotlib display."""
        if not self.matplotlib_available:
            print("Matplotlib is not available. Cannot update display.")
            return

        self.ax.clear()
        self.ax.set_xlim([-1, 9])
        self.ax.set_ylim([-6, 2])
        self.ax.set_zlim([0, 3])
        self.ax.set_aspect("equal", adjustable="box")
        self.ax.set_xlabel("X")
        self.ax.set_ylabel("Y")
        self.ax.set_zlabel("Z")
        
        self.world.update()
        self.world.add_to_axes(self.ax)
        
        # Add cameras to display
        for cam in self.cameras:
            cam.add_to_axes(self.ax)
        
        plt.draw()
        plt.pause(0.001)
    
    def do_add_node(self, arg):
        """Add a new node: add_node <name> [parent_name]"""
        args = arg.split()
        if len(args) < 1:
            print("Usage: add_node <name> [parent_name]")
            return
        
        name = args[0]
        parent_name = args[1] if len(args) > 1 else "root"
        
        if name in self.node_by_name:
            print(f"Node '{name}' already exists")
            return
        
        if parent_name not in self.node_by_name:
            print(f"Parent node '{parent_name}' not found")
            return
        
        parent = self.node_by_name[parent_name]
        node = Node3D(parent)
        self.node_by_name[name] = node
        
        print(f"Added node '{name}' under '{parent_name}'")
        self.update_display()
    
    def do_add_cube(self, arg):
        """Add a cube to a node: add_cube <node_name> <size>"""
        args = arg.split()
        if len(args) < 2:
            print("Usage: add_cube <node_name> <size>")
            return
        
        node_name = args[0]
        try:
            size = float(args[1])
        except ValueError:
            print("Size must be a number")
            return
        
        if node_name not in self.node_by_name:
            print(f"Node '{node_name}' not found")
            return
        
        node = self.node_by_name[node_name]
        cube = Cube(node, size)
        self.cubes.append(cube)
        
        print(f"Added cube of size {size} to node '{node_name}'")
        self.update_display()
    
    def do_add_camera(self, arg):
        """Add a camera: add_camera <name> <hfov_deg> <aspect>"""
        args = arg.split()
        if len(args) < 3:
            print("Usage: add_camera <name> <hfov_deg> <aspect>")
            return
        
        name = args[0]
        try:
            hfov = float(args[1])
            aspect = float(args[2])
        except ValueError:
            print("hfov and aspect must be numbers")
            return
        
        if name in self.node_by_name:
            print(f"Name '{name}' already exists")
            return
        
        cam = Camera3D(self.world, hfov=hfov, aspect=aspect)
        self.node_by_name[name] = cam
        self.cameras.append(cam)
        
        print(f"Added camera '{name}' with hfov={hfov}°, aspect={aspect}")
        self.update_display()
    
    def do_move(self, arg):
        """Plan a move for a node: move <node_name> <x> <y> <z>"""
        args = arg.split()
        if len(args) < 4:
            print("Usage: move <node_name> <x> <y> <z>")
            print("  This plans a move. Use 'animate' to execute it.")
            return
        
        node_name = args[0]
        try:
            x, y, z = float(args[1]), float(args[2]), float(args[3])
        except ValueError:
            print("Coordinates must be numbers")
            return
        
        if node_name not in self.node_by_name:
            print(f"Node '{node_name}' not found")
            return
        
        node = self.node_by_name[node_name]
        
        # Plan the move by setting the target transform
        move_transform = T(x, y, z)
        # Apply move to current transform to get target
        target_transform = pytr.concat(move_transform, node.transform)
        node.transform = target_transform
        
        print(f"Planned move for '{node_name}' by ({x}, {y}, {z})")
        print(f"  Use 'animate {node_name}' to execute the planned transformation")
    
    def do_rotate(self, arg):
        """Plan a rotation for a node: rotate <node_name> <rx> <ry> <rz>"""
        args = arg.split()
        if len(args) < 4:
            print("Usage: rotate <node_name> <rx> <ry> <rz>")
            print("  This plans a rotation. Use 'animate' to execute it.")
            return
        
        node_name = args[0]
        try:
            rx, ry, rz = float(args[1]), float(args[2]), float(args[3])
        except ValueError:
            print("Rotation angles must be numbers")
            return
        
        if node_name not in self.node_by_name:
            print(f"Node '{node_name}' not found")
            return
        
        node = self.node_by_name[node_name]
        
        # Plan the rotation by setting the target transform
        rotate_transform = R(rx, ry, rz)
        # Apply rotation to current transform to get target
        target_transform = pytr.concat(rotate_transform, node.transform)
        node.transform = target_transform
        
        print(f"Planned rotation for '{node_name}' by ({rx}, {ry}, {rz}) degrees")
        print(f"  Use 'animate {node_name}' to execute the planned transformation")
    
    def do_transform(self, arg):
        """Apply transform to node: transform <node_name> <x> <y> <z> <rx> <ry> <rz>"""
        args = arg.split()
        if len(args) < 7:
            print("Usage: transform <node_name> <x> <y> <z> <rx> <ry> <rz>")
            return
        
        node_name = args[0]
        try:
            x, y, z = float(args[1]), float(args[2]), float(args[3])
            rx, ry, rz = float(args[4]), float(args[5]), float(args[6])
        except ValueError:
            print("All values must be numbers")
            return
        
        if node_name not in self.node_by_name:
            print(f"Node '{node_name}' not found")
            return
        
        node = self.node_by_name[node_name]
        node.apply_transform(TR(x, y, z, rx, ry, rz))
        
        print(f"Applied transform to '{node_name}': pos({x}, {y}, {z}), rot({rx}, {ry}, {rz})")
        self.update_display()
    
    def do_animate(self, arg):
        """Execute planned transformations: animate <node_name> [duration_seconds]"""
        args = arg.split()
        if len(args) < 1:
            print("Usage: animate <node_name> [duration_seconds]")
            print("  If duration is not supplied, animation is instant")
            return
        
        node_name = args[0]
        try:
            duration = float(args[1]) if len(args) > 1 else 0.0  # Default to instant
        except ValueError:
            print("Duration must be a number")
            return
        
        if node_name not in self.node_by_name:
            print(f"Node '{node_name}' not found")
            return
        
        node = self.node_by_name[node_name]
        
        if duration <= 0:
            # Instant animation - just update the world
            self.world.update()
            print(f"Instantly executed planned transformation for '{node_name}'")
            if self.matplotlib_available:
                self.update_display()
            return
        
        # Timed animation using the node's built-in system
        if self.animation_running:
            print("Animation already running. Use 'stop' first.")
            return
        
        self.animation_running = True
        self.animation_paused = False
        self.animation_thread = threading.Thread(
            target=self._run_node_animation,
            args=(node_name, duration)
        )
        self.animation_thread.start()
        
        print(f"Started animation of '{node_name}' for {duration}s")
        print(f"  Executing planned transformation...")
    
    def _run_node_animation(self, node_name: str, seconds: float):
        """Run animation in background thread using Node3D's built-in system."""
        node = self.node_by_name[node_name]
        fps = 25
        frames = int(seconds * fps)
        
        # Store the starting transform for animation
        start_transform = node.transform.copy()
        
        for i in range(frames):
            if not self.animation_running:
                break
            
            # Check if animation is paused
            while self.animation_paused and self.animation_running:
                time.sleep(0.1)  # Wait while paused
                if not self.animation_running:
                    return  # Animation was stopped while paused
            
            t = i / frames
            # Use the node's built-in animation system
            node._update_animation(t)
            
            # Update display in main thread
            self.command_queue.put(("update", None))
            time.sleep(1/fps)
        
        # Animation completed - update the world
        self.world.update()
        
        # Animation completed
        self.animation_running = False
        self.animation_paused = False
        print(f"Animation of '{node_name}' completed")
    
    def do_stop(self, arg):
        """Stop current animation."""
        if self.animation_running or self.animation_paused:
            self.animation_running = False
            self.animation_paused = False
            if self.animation_thread:
                self.animation_thread.join()
            print("Animation stopped")
        else:
            print("No animation running")
    
    def do_pause(self, arg):
        """Pause current animation."""
        if self.animation_running and not self.animation_paused:
            self.animation_paused = True
            print("Animation paused")
        elif self.animation_paused:
            print("Animation is already paused")
        else:
            print("No animation running to pause")
    
    def do_resume(self, arg):
        """Resume paused animation."""
        if self.animation_paused:
            self.animation_paused = False
            self.animation_running = True
            print("Animation resumed")
        elif self.animation_running:
            print("Animation is already running")
        else:
            print("No paused animation to resume")
    
    def do_tree(self, arg):
        """Show only the node hierarchy tree."""
        print("\nWorld Structure:")
        self._print_tree(self.world, "", is_last=True)
    
    def do_list(self, arg):
        """List all nodes and objects in tree format."""
        print("\nWorld Structure:")
        self._print_tree(self.world, "", is_last=True)
        
        print(f"\nSummary:")
        print(f"  Cubes: {len(self.cubes)}")
        print(f"  Cameras: {len(self.cameras)}")
        
        # Show animation state
        if self.animation_running and not self.animation_paused:
            print("  Animation: Running")
        elif self.animation_paused:
            print("  Animation: Paused")
        else:
            print("  Animation: Stopped")
    
    def do_planned(self, arg):
        """Show planned transformations for all nodes."""
        planned_nodes = []
        for name, node in self.node_by_name.items():
            if name != "root" and hasattr(node, 'start_trsf') and node.start_trsf is not None:
                # Check if there's a planned transformation (different from start)
                if not np.array_equal(node.transform, node.start_trsf):
                    planned_nodes.append(name)
        
        if not planned_nodes:
            print("No planned transformations")
            return
        
        print("\n📋 Planned Transformations:")
        for node_name in planned_nodes:
            node = self.node_by_name[node_name]
            # Extract position from transform matrix
            start_pos = node.start_trsf[:3, 3]
            target_pos = node.transform[:3, 3]
            print(f"  {node_name}: {start_pos} → {target_pos}")
            print(f"    Use 'animate {node_name}' to execute")
    
    def do_status(self, arg):
        """Show current world status in terminal-friendly format."""
        print("\n" + "="*50)
        print("WORLD STATUS")
        print("="*50)
        
        # Show tree structure
        print("\n🌳 World Structure:")
        self._print_tree_terminal(self.world, "", is_last=True)
        
        # Show animation state
        print(f"\n🎬 Animation State:")
        if self.animation_running and not self.animation_paused:
            print("  ▶️  Running")
        elif self.animation_paused:
            print("  ⏸️  Paused")
        else:
            print("  ⏹️  Stopped")
        
        # Show planned transformations
        planned_nodes = []
        for name, node in self.node_by_name.items():
            if name != "root" and hasattr(node, 'start_trsf') and node.start_trsf is not None:
                # Check if there's a planned transformation (different from start)
                if not np.array_equal(node.transform, node.start_trsf):
                    planned_nodes.append(name)
        
        if planned_nodes:
            print(f"\n📋 Planned Transformations: {len(planned_nodes)}")
            for node_name in planned_nodes:
                print(f"  • {node_name}")
        else:
            print(f"\n📋 Planned Transformations: None")
        
        # Show matplotlib status
        print(f"\n🖥️  Visualization:")
        if self.matplotlib_available:
            print("  ✓ 3D window available")
        else:
            print("  ⚠ Terminal-only mode")
        
        print("="*50)
    
    def _print_tree(self, node: Node3D, prefix: str, is_last: bool):
        """Recursively print the node tree with proper indentation."""
        # Get node name (try to find it in node_by_name)
        node_name = "root"
        for name, n in self.node_by_name.items():
            if n is node:
                node_name = name
                break
        
        # Print current node
        connector = "└── " if is_last else "├── "
        print(f"{prefix}{connector}{node_name}: {type(node).__name__}")
        
        # Print objects attached to this node
        objects = []
        for cube in self.cubes:
            if hasattr(cube, 'parent') and cube.parent is node:
                objects.append(cube)
        
        for i, obj in enumerate(objects):
            obj_connector = "└── " if i == len(objects) - 1 else "├── "
            obj_prefix = prefix + ("    " if is_last else "│   ")
            print(f"{obj_prefix}{obj_connector}{type(obj).__name__}")
        
        # Print children
        children = [n for n in self.node_by_name.values() if hasattr(n, 'parent') and n.parent is node]
        for i, child in enumerate(children):
            child_prefix = prefix + ("    " if is_last else "│   ")
            self._print_tree(child, child_prefix, i == len(children) - 1)
    
    def _print_tree_terminal(self, node: Node3D, prefix: str, is_last: bool):
        """Print tree structure in terminal-friendly format."""
        # Get node name
        node_name = "root"
        for name, n in self.node_by_name.items():
            if n is node:
                node_name = name
                break
        
        # Print current node
        connector = "└── " if is_last else "├── "
        print(f"{prefix}{connector}{node_name}: {type(node).__name__}")
        
        # Print objects attached to this node
        objects = []
        for cube in self.cubes:
            if hasattr(cube, 'parent') and cube.parent is node:
                objects.append(cube)
        
        for i, obj in enumerate(objects):
            obj_connector = "└── " if i == len(objects) - 1 else "├── "
            obj_prefix = prefix + ("    " if is_last else "│   ")
            print(f"{obj_prefix}{obj_connector}{type(obj).__name__}")
        
        # Print children
        children = [n for n in self.node_by_name.values() if hasattr(n, 'parent') and n.parent is node]
        for i, child in enumerate(children):
            child_prefix = prefix + ("    " if is_last else "│   ")
            self._print_tree_terminal(child, child_prefix, i == len(children) - 1)
    
    def do_save(self, arg):
        """Save current world state to YAML: save <filename>"""
        if not arg:
            print("Usage: save <filename>")
            return
        
        try:
            config = self._export_config()
            with open(arg, 'w') as f:
                yaml.dump(config, f, default_flow_style=False)
            print(f"Saved world to {arg}")
        except Exception as e:
            print(f"Error saving: {e}")
    
    def _export_config(self) -> Dict[str, Any]:
        """Export current world state to config dict."""
        config = {
            "scene": {
                "fps": 25,
                "axes_limits": {
                    "x": [-1, 9],
                    "y": [-6, 2],
                    "z": [0, 3]
                }
            },
            "cameras": {
                "defaults": {
                    "hfov_deg": 60,
                    "aspect": 4/3
                },
                "list": []
            },
            "nodes": {
                "objects": [],
                "children": []
            }
        }
        
        # Export cameras
        for cam in self.cameras:
            # Extract transform from camera
            transform = cam.transform
            # Convert to readable format (simplified)
            config["cameras"]["list"].append({
                "hfov_deg": 60,  # Default - could extract from camera if needed
                "aspect": 4/3,   # Default - could extract from camera if needed
                "transform": {
                    "translate": [transform[0, 3], transform[1, 3], transform[2, 3]]
                }
            })
        
        # Export world objects and children (simplified)
        # This would need more complex logic to fully reconstruct the hierarchy
        
        return config
    
    def do_quit(self, arg):
        """Exit the CLI."""
        if self.animation_running or self.animation_paused:
            self.animation_running = False
            self.animation_paused = False
            if self.animation_thread:
                self.animation_thread.join()
        print("Goodbye!")
        return True
    
    def do_exit(self, arg):
        """Exit the CLI."""
        return self.do_quit(arg)
    
    def do_reset(self, arg):
        """Reset node transforms: reset <node_name> [initial|identity]"""
        args = arg.split()
        if len(args) < 1:
            print("Usage: reset <node_name> [initial|identity]")
            print("  initial: Reset to initial transform from config")
            print("  identity: Reset to identity transform (no rotation/translation)")
            return
        
        node_name = args[0]
        reset_type = args[1] if len(args) > 1 else "identity"
        
        if node_name not in self.node_by_name:
            print(f"Node '{node_name}' not found")
            return
        
        node = self.node_by_name[node_name]
        
        if reset_type == "initial":
            # Reset to initial transform from config
            if node_name in self.initial_transforms:
                node.set_transform(self.initial_transforms[node_name])
                print(f"Reset '{node_name}' to initial transform from config")
            else:
                print(f"No initial transform stored for '{node_name}'")
                return
        elif reset_type == "identity":
            # Reset to identity transform
            node.set_transform(np.eye(4))
            print(f"Reset '{node_name}' to identity transform")
        else:
            print(f"Unknown reset type: {reset_type}. Use 'initial' or 'identity'")
            return
        
        self.update_display()
    
    def do_reset_all(self, arg):
        """Reset all nodes to identity transforms."""
        if arg.strip():
            print("Usage: reset_all (no arguments needed)")
            return
        
        count = 0
        for name, node in self.node_by_name.items():
            if name != "root":  # Don't reset the world root
                node.set_transform(np.eye(4))
                count += 1
        
        print(f"Reset {count} nodes to identity transforms")
        self.update_display()
    
    def default(self, line):
        """Handle unknown commands."""
        print(f"Unknown command: {line}")
        print("Type 'help' for available commands")
    
    def emptyline(self):
        """Do nothing on empty line."""
        pass
    
    def postcmd(self, stop, line):
        """Check for pending display updates."""
        try:
            while not self.command_queue.empty():
                cmd, data = self.command_queue.get_nowait()
                if cmd == "update":
                    self.update_display()
        except queue.Empty:
            pass
        return stop

def main():
    parser = argparse.ArgumentParser(description="Interactive CLI for world simulation")
    parser.add_argument("--config", help="Path to YAML config file to load initially")
    args = parser.parse_args()
    
    try:
        cli = WorldCLI(args.config)
        cli.cmdloop()
    except KeyboardInterrupt:
        print("\nExiting...")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
