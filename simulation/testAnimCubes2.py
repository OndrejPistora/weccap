import pytransform3d.transformations as pytr
import pytransform3d.rotations as pyr
import numpy as np
import matplotlib.pyplot as plt
from pyquaternion import Quaternion
from Node3D import Node3D, World3D, Cube, draw_plt, Tx, Ty, Tz, Rx, Ry, Rz, T, R, TR 
from helpers import delay

if __name__ == "__main__":
    # Create the figure and 3D axes
    fig = plt.figure()
    ax = fig.add_subplot(111, projection='3d')
    plt.ion()

    # Set initial plot limits
    ax.set_xlim([-1, 9])
    ax.set_ylim([-2, 2])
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

    node4 = Node3D(world)
    cube4 = Cube(node4, 1)

    # Set transformations
    node1.set_transform(Tx(2))
    node2.set_transform(Tx(4))
    node3.set_transform(Tx(6))
    node4.set_transform(Tx(8))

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

    # node2.apply_transform(pytr.concat(Rx(90), Ry(90), Rz(90)))
    world.animate(1)
    delay(1)

    node3.apply_transform(Rx(90) @ Ry(90) @ Rz(90))
    world.animate(1)
    delay(1)

    node4.apply_transform(TR(0, 0, 0, 90, 90, 90))
    world.animate(1)
    delay(1)

    # print(Tz(2) @ Rx(90))

    input("Press [enter] to exit.")
