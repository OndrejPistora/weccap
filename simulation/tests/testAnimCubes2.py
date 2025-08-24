import pytransform3d.transformations as pytr
import pytransform3d.rotations as pyr
import numpy as np
import matplotlib.pyplot as plt
from pyquaternion import Quaternion
from Node3D import Node3D, World3D, Cube, Camera3D, draw_plt, Tx, Ty, Tz, Rx, Ry, Rz, T, R, TR 
from helpers import delay

def delay(seconds):
    time.sleep(seconds)

if __name__ == "__main__":
    # Create the figure and 3D axes
    fig = plt.figure(figsize=(15, 9))
    ax = fig.add_subplot(221, projection='3d')
    plt.ion()

    #Camera figures and axes
    cameras = []
    camera_axes2d = []

    # Set initial plot limits
    ax.set_xlim([-1, 9])
    ax.set_ylim([-6, 2])
    ax.set_zlim([0, 3])
    ax.set_aspect('equal', adjustable='box')

    # Set labels
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')

    # Setup nodes and objects
    world = World3D()
    cube0 = Cube(world, 1)
    
    node1 = Node3D(world)
    cube1 = Cube(node1, 1)

    node2 = Node3D(world)
    cube2 = Cube(node2, 1)
    
    node3 = Node3D(world)
    cube3 = Cube(node3, 1)

    cubes = [cube0, cube1, cube2, cube3]

    # Camera setup
    camera0 = Camera3D(world)
    camera0.apply_transform(T(3, -5, 0))
    camera0.apply_transform(Rx(-90))
    camera0.add_to_axes(ax)
    cameras.append(camera0)

    camera1 = Camera3D(world)
    camera1.apply_transform(T(5, -5, 0))
    camera1.apply_transform(Rx(-90))
    camera1.add_to_axes(ax)
    cameras.append(camera1)

    camera2 = Camera3D(world)
    camera2.apply_transform(T(6, -5, 0))
    camera2.apply_transform(Rx(-90))
    camera2.add_to_axes(ax)
    cameras.append(camera2)

    for i, cam in enumerate(cameras):
        axc = fig.add_subplot(222 + i)
        axc.set_xlim(-1, 1)
        axc.set_ylim(-1 / cam.aspect, 1 / cam.aspect)
        axc.invert_yaxis()
        axc.set_xlabel('x_proj')
        axc.set_ylabel('y_proj')
        axc.set_title(f'Camera {i}')
        camera_axes2d.append(axc)

    world.cubes = cubes
    world.cameras = cameras
    world.camera_axes2d = camera_axes2d

    # Set transformations
    node1.set_transform(Tx(2))
    node2.set_transform(Tx(4))
    node3.set_transform(Tx(6))

    # Add to axes
    world.update()
    world.add_to_axes(ax)
    draw_plt(1)

    # Animate or update without animation
    node1.apply_transform(Rx(90))
    world.animate(1)
    delay(1)

    node1.apply_transform(Ry(90))
    world.animate(1)
    delay(1)

    node1.apply_transform(Rz(90))
    world.animate(1)
    delay(1)

    node2.apply_transform(Rx(90) @ Ry(90) @ Rz(90))
    world.animate(1)
    delay(1)

    node3.apply_transform(TR(0, 0, 0, 90, 90, 90))
    world.animate(1)
    delay(1)

    input("Press [enter] to exit.")
