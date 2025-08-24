import argparse
import sys
from typing import Any, Dict, List, Tuple

import matplotlib.pyplot as plt
import numpy as np

try:
    import tomllib  # Python 3.11+
except Exception:  # pragma: no cover
    tomllib = None  # type: ignore

try:
    import yaml  # provided by pyyaml optional dependency
except Exception as exc:  # pragma: no cover
    yaml = None  # type: ignore

from Node3D import (
    World3D,
    Node3D,
    Cube,
    Camera3D,
    draw_plt,
    Tx,
    Ty,
    Tz,
    Rx,
    Ry,
    Rz,
    T,
    R,
    TR,
)


def load_config(path: str) -> Dict[str, Any]:
    if path.endswith(".yaml") or path.endswith(".yml"):
        if yaml is None:
            raise RuntimeError("pyyaml is required to load YAML configs. Install with: uv pip install .[simulation]")
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    if path.endswith(".toml"):
        if tomllib is None:
            raise RuntimeError("tomllib is unavailable. Use Python 3.11+ for TOML or use YAML instead.")
        with open(path, "rb") as f:
            return tomllib.load(f)  # type: ignore
    raise ValueError("Unsupported config format. Use .yaml/.yml or .toml")


def apply_initial_transform(node: Node3D, tr: Dict[str, Any]) -> None:
    translate = tr.get("translate")
    rotate = tr.get("rotate_euler_deg")
    if translate is not None:
        node.apply_transform(T(*translate))
    if rotate is not None:
        node.apply_transform(R(*rotate))


def _apply_initial_transform_if_present(node: Node3D, node_def: Dict[str, Any]) -> None:
    initial_tr = node_def.get("initial_transform")
    if initial_tr:
        apply_initial_transform(node, initial_tr)


def _build_nodes_recursive(node_defs: List[Dict[str, Any]], parent: Node3D, node_by_name: Dict[str, Node3D], cubes: List[Cube]) -> None:
    for nd in node_defs:
        name = nd.get("name")
        print(f"Creating node with name: '{name}'")
        node = Node3D(parent)
        if name:
            node_by_name[name] = node
            print(f"Added node '{name}' to node_by_name. Current keys: {list(node_by_name.keys())}")
        _apply_initial_transform_if_present(node, nd)

        # Create objects attached to this node (e.g., cubes)
        for obj in nd.get("objects", []) or []:
            if obj.get("type") == "cube":
                size = float(obj.get("size", 1.0))
                cubes.append(Cube(node, size))

        children = nd.get("children", [])
        if isinstance(children, list) and children:
            _build_nodes_recursive(children, node, node_by_name, cubes)


def build_world(cfg: Dict[str, Any]):
    scene = cfg.get("scene", {})
    axes_limits = scene.get("axes_limits", {})

    fig = plt.figure(figsize=(15, 9))
    ax = fig.add_subplot(221, projection="3d")
    plt.ion()

    if axes_limits:
        ax.set_xlim(axes_limits.get("x", [-1, 9]))
        ax.set_ylim(axes_limits.get("y", [-6, 2]))
        ax.set_zlim(axes_limits.get("z", [0, 3]))
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")

    world = World3D()

    node_by_name: Dict[str, Node3D] = {"root": world}
    # Tree-structured nodes and objects. Support either a list of nodes or a single root node (e.g., 'world').
    node_defs = cfg.get("nodes")
    print(f"node_defs type: {type(node_defs)}")
    print(f"node_defs content: {node_defs}")
    cubes: List[Cube] = []
    if isinstance(node_defs, dict):
        print("Treating node_defs as root node definition")
        # Treat this dict as the root node definition; apply any initial transform to the world
        _apply_initial_transform_if_present(world, node_defs)
        # Create objects attached directly to world
        for obj in node_defs.get("objects", []) or []:
            if obj.get("type") == "cube":
                size = float(obj.get("size", 1.0))
                cubes.append(Cube(world, size))
        # Build its children recursively
        children = node_defs.get("children", [])
        print(f"Children from root: {children}")
        if isinstance(children, list) and children:
            print("Calling _build_nodes_recursive with children")
            _build_nodes_recursive(children, world, node_by_name, cubes)
        else:
            print("No children or children is not a list")
    elif isinstance(node_defs, list) and node_defs:
        print("Treating node_defs as list of nodes")
        _build_nodes_recursive(node_defs, world, node_by_name, cubes)
    else:
        print("No node_defs found or node_defs is empty")

    # Also support optional top-level objects (attached to world) if provided
    for o in cfg.get("objects", []):
        if o.get("type") != "cube":
            continue
        size = float(o.get("size", 1.0))
        cubes.append(Cube(world, size))

    # Load cameras
    cameras: List[Camera3D] = []
    camera_axes2d = []
    
    # Get camera defaults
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
    
    for idx, c in enumerate(camera_list):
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
        
        cam = Camera3D(world, hfov=hfov, aspect=aspect)
        tr = c.get("transform", {})
        apply_initial_transform(cam, tr)
        cam.add_to_axes(ax)
        cameras.append(cam)

    # Reserve simple subplots for up to three cameras like testAnimCubes2.py
    for i, cam in enumerate(cameras[:3]):
        axc = fig.add_subplot(222 + i)
        axc.set_xlim(-1, 1)
        axc.set_ylim(-1 / cam.aspect, 1 / cam.aspect)
        axc.invert_yaxis()
        axc.set_xlabel("x_proj")
        axc.set_ylabel("y_proj")
        axc.set_title(f"Camera {i}")
        camera_axes2d.append(axc)

    world.cubes = cubes
    world.cameras = cameras
    world.camera_axes2d = camera_axes2d

    world.update()
    world.add_to_axes(ax)
    draw_plt(1)

    return world, fig, ax, node_by_name


def apply_actions(node_by_name: Dict[str, Node3D], actions: List[Dict[str, Any]]) -> None:
    for act in actions:
        node_name = act["node"]
        node = node_by_name[node_name]
        if "rotate_euler_deg" in act:
            rx, ry, rz = act["rotate_euler_deg"]
            node.apply_transform(R(rx, ry, rz))
        if "translate" in act:
            x, y, z = act["translate"]
            node.apply_transform(T(x, y, z))
        if "tr_euler_deg" in act:
            x, y, z, rx, ry, rz = act["tr_euler_deg"]
            node.apply_transform(TR(x, y, z, rx, ry, rz))


def run_from_config(cfg_path: str) -> None:
    cfg = load_config(cfg_path)
    world, fig, ax, node_by_name = build_world(cfg)

    # Debug: Print what nodes were built
    print(f"Built nodes: {list(node_by_name.keys())}")
    
    # Ensure referenced nodes in script exist
    for step in cfg.get("script", []):
        for act in step.get("actions", []):
            ref = act.get("node")
            if ref is not None:
                print(f"Checking reference to node: '{ref}'")
                assert ref in node_by_name, f"Node '{ref}' referenced in script but not defined. Available nodes: {list(node_by_name.keys())}"

    # Name cameras for scripting if needed
    for i, cam in enumerate(getattr(world, "cameras", [])):
        node_by_name[f"cam{i}"] = cam

    script = cfg.get("script", [])
    fps = int(cfg.get("scene", {}).get("fps", 25))
    for step in script:
        actions = step.get("actions", [])
        apply_actions(node_by_name, actions)
        seconds = float(step.get("animate_seconds", 1))
        world.animate(seconds, fps=fps)

    input("Press [enter] to exit.")


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description="Run a YAML/TOML-configured 3D simulation world")
    parser.add_argument("--config", required=True, help="Path to YAML or TOML config file")
    args = parser.parse_args(argv)
    run_from_config(args.config)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))


