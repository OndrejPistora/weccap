# WECCAP Simulation Module

This module provides a 3D world simulation system for testing and developing the WECCAP motion capture pipeline. It includes both YAML-based configuration and an interactive CLI for real-time manipulation.

## Features

- **3D Scene Graph**: Hierarchical node-based world structure
- **Real-time Visualization**: Matplotlib-based 3D rendering
- **YAML Configuration**: Declarative world setup
- **Interactive CLI**: Live world manipulation and animation
- **Camera Simulation**: Virtual cameras with configurable parameters
- **Animation System**: Smooth transformations and keyframe-based motion

## Quick Start

### 1. Basic YAML Configuration

Create a world configuration file (`world_config.yaml`):

```yaml
scene:
  fps: 25
  axes_limits:
    x: [-1, 9]
    y: [-6, 2]
    z: [0, 3]

cameras:
  - name: cam0
    hfov_deg: 60
    aspect: 1.3333
    transform:
      translate: [3, -5, 0]
      rotate_euler_deg: [-90, 0, 0]

nodes:
  objects:
    - name: cube0
      type: cube
      size: 1.0
  children:
    - name: node1
      initial_transform:
        translate: [2, 0, 0]
      objects:
        - name: cube1
          type: cube
          size: 1.0

script:
  - actions:
      - node: node1
        rotate_euler_deg: [90, 0, 0]
    animate_seconds: 1
```

### 2. Run with YAML Config

```bash
# Run the world simulation with your config
python simulation/world_runner.py --config world_config.yaml
```

### 3. Interactive CLI

```bash
# Start interactive CLI (optionally with initial config)
python simulation/world_cli.py --config world_config.yaml
```

## YAML Configuration Reference

### Scene Settings

```yaml
scene:
  fps: 25                    # Animation frames per second
  axes_limits:               # 3D plot boundaries
    x: [-1, 9]
    y: [-6, 2]
    z: [0, 3]
```

### Cameras

```yaml
cameras:
  # Global camera defaults (applied to all cameras unless overridden)
  defaults:
    hfov_deg: 60            # Horizontal field of view (degrees)
    aspect: 1.3333          # Aspect ratio (width/height)
  
  # Individual camera definitions
  list:
    - name: cam0             # Camera identifier
      # Uses defaults: hfov_deg: 60, aspect: 1.3333
      transform:              # Camera pose
        translate: [3, -5, 0] # Position [x, y, z]
        rotate_euler_deg: [-90, 0, 0]  # Rotation [rx, ry, rz] in degrees
    
    - name: cam1
      # Override default hfov only
      hfov_deg: 45          # Wide-angle camera
      # Uses default aspect: 1.3333
      transform:
        translate: [5, -5, 0]
        rotate_euler_deg: [-90, 0, 0]
    
    - name: cam2
      # Override both defaults
      hfov_deg: 90          # Ultra-wide angle
      aspect: 16/9          # Widescreen format
      transform:
        translate: [6, -5, 0]
        rotate_euler_deg: [-90, 0, 0]

# Alternative: Simple format (backward compatible)
cameras:
  - name: cam0
    hfov_deg: 60
    aspect: 1.3333
    transform:
      translate: [3, -5, 0]
      rotate_euler_deg: [-90, 0, 0]
```

**Benefits of the new format:**
- **DRY principle**: Set common camera parameters once in defaults
- **Flexibility**: Override only what you need for specific cameras
- **Maintainability**: Change defaults to affect all cameras at once
- **Backward compatibility**: Old simple format still works
- **Scalability**: Easy to add many cameras with consistent parameters

### Nodes and Objects

```yaml
nodes:
  objects:                   # Objects attached to world root
    - name: cube0
      type: cube
      size: 1.0
  children:                  # Child nodes
    - name: node1
      initial_transform:     # Initial pose
        translate: [2, 0, 0]
      objects:               # Objects attached to this node
        - name: cube1
          type: cube
          size: 1.0
      children:              # Nested children (recursive)
        - name: node1_1
          initial_transform:
            translate: [0, 1, 0]
```

### Animation Scripts

```yaml
script:
  - actions:                 # List of transformations
      - node: node1          # Target node
        rotate_euler_deg: [90, 0, 0]  # Rotation
      - node: node2
        translate: [1, 0, 0]          # Translation
    animate_seconds: 1       # Duration for this step
```

## CLI Commands

### Node Management

```bash
# Add a new node
add_node <name> [parent_name]

# Examples:
add_node test_node          # Add to world root
add_node child_node node1   # Add as child of node1
```

### Object Management

```bash
# Add a cube to a node
add_cube <node_name> <size>

# Examples:
add_cube node1 0.5         # Add 0.5-size cube to node1
add_cube root 2.0          # Add 2.0-size cube to world root
```

### Camera Management

```bash
# Add a camera
add_camera <name> <hfov_deg> <aspect>

# Examples:
add_camera cam3 45 1.0     # Add 45° FOV camera with 1:1 aspect
add_camera wide_cam 90 16/9 # Add wide-angle camera
```

### Transformations

```bash
# Plan a move for a node (relative to current position)
move <node_name> <x> <y> <z>

# Plan a rotation for a node (relative to current orientation)
rotate <node_name> <rx> <ry> <rz>

# Apply combined transform
transform <node_name> <x> <y> <z> <rx> <ry> <rz>

# Reset node transforms
reset <node_name> [initial|identity]  # Reset to initial config or identity
reset_all                              # Reset all nodes to identity

# Examples:
move node1 1 0 0                      # Plan move by (1, 0, 0) from current position
rotate node1 0 90 0                   # Plan rotation 90° around Y-axis from current rotation
transform node1 1 2 3 45 0 0          # Move to (1,2,3) and rotate 45° around X
reset node1 initial                    # Reset node1 to its initial config position
reset node1 identity                   # Reset node1 to origin with no rotation
reset_all                              # Reset all nodes to origin
```

### Animation

```bash
# Execute planned transformations
animate <node_name> [duration_seconds]

# Control animation
pause                        # Pause current animation
resume                       # Resume paused animation
stop                         # Stop animation completely

# Examples:
animate node1                # Instantly execute planned transformations
animate node1 3              # Execute planned transformations over 3 seconds
pause                        # Pause the animation
resume                       # Resume from where it was paused
stop                         # Stop animation completely
```

### Planning

```bash
# Show planned transformations
planned                      # List all planned transformations
clear_planned                # Clear all planned transformations

# Workflow:
move node1 1 0 0            # Plan a move
rotate node1 0 90 0         # Plan a rotation
planned                      # See what's planned
animate node1 2              # Execute over 2 seconds
```

**Animation States:**
- **Running**: Animation is actively playing
- **Paused**: Animation is paused and can be resumed
- **Stopped**: No animation is running
- **Completed**: Animation finished naturally (returns to Stopped state)

### Utilities

```bash
status                      # Show world status in terminal-friendly format
list                        # Show all nodes, objects, and animation state
tree                        # Show only the node hierarchy tree
save <filename>             # Save current world to YAML
quit                        # Exit CLI
```

## Examples

### 1. Simple Moving Cube

```bash
# Start CLI
python simulation/world_cli.py

# Create a moving cube
add_node cube_node
add_cube cube_node 1.0
animate cube_node 0 360 0 3      # Full rotation over 3 seconds
```

### 2. Multi-Camera Setup

```bash
# Add multiple cameras around the scene
add_camera cam1 60 4/3
add_camera cam2 60 4/3
add_camera cam3 60 4/3

# Position cameras
move cam1 5 -5 0
move cam2 -5 -5 0
move cam3 0 -5 5
```

### 3. Complex Animation Sequence

```bash
# Create a node with multiple children
add_node base
add_cube base 2.0
add_node arm base
add_cube arm 0.5
add_node hand arm
add_cube hand 0.3

# Animate the arm
animate arm 0 90 0 2             # Rotate 90° around Y over 2 seconds
animate hand 0 0 45               # Instantly rotate hand 45° around Z
```

## Integration with WECCAP

The simulation module is designed to integrate with the main WECCAP system:

1. **Camera Poses**: Use CLI to position cameras, then export poses
2. **Object Tracking**: Create moving objects to test tracking algorithms
3. **Calibration**: Generate known 3D-2D correspondences for camera calibration
4. **Testing**: Validate motion capture pipeline with controlled scenarios

## File Structure

```
simulation/
├── README.md              # This file
├── world_cli.py           # Interactive CLI interface
├── world_runner.py        # YAML-based world runner
├── world_config.yaml      # Example configuration
├── Node3D.py             # Core 3D scene graph classes
├── cube.py               # Cube geometry
├── helpers.py            # Utility functions
├── testAnimCubes.py      # Basic animation examples
├── testAnimCubes2.py     # Multi-camera examples
└── testRots.py           # Rotation examples
```

## Dependencies

- `matplotlib` - 3D visualization
- `numpy` - Numerical operations
- `pytransform3d` - 3D transformations
- `pyrr` - Matrix operations
- `PyYAML` - YAML parsing

## Troubleshooting

### Common Issues

1. **"Node not found" errors**: Ensure node names match exactly (case-sensitive)
2. **Display not updating**: Use `list` command to verify node existence
3. **Animation conflicts**: Use `stop` before starting new animations
4. **YAML parsing errors**: Check YAML syntax and indentation

### Debug Commands

```bash
list                        # Show current world state
# Check node hierarchy and transforms
```

## Contributing

To extend the simulation system:

1. **Add new object types**: Extend the `Poly3D` class in `Node3D.py`
2. **New CLI commands**: Add methods to `WorldCLI` class in `world_cli.py`
3. **Additional transforms**: Extend transform functions in `Node3D.py`
4. **Export formats**: Enhance `_export_config()` method for different file types

## License

This simulation module is part of the WECCAP project and follows the same license terms.