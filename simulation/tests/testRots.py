import pytransform3d.transformations as pytr
import pytransform3d.rotations as pyr
import numpy as np
import matplotlib.pyplot as plt
from pyquaternion import Quaternion
from Node3D import Node3D, World3D, Cube, draw_plt, Tx, Ty, Tz, Rx, Ry, Rz, T, R, TR 
from helpers import delay


def run_test_XYZ():
    world = World3D()
    node0 = Node3D(world)
    node1 = Node3D(world)
    node2 = Node3D(world)

    rx = np.random.uniform(-180, 180)
    ry = np.random.uniform(-180, 180)
    rz = np.random.uniform(-180, 180)

    node0.apply_transform(Rx(rx))
    node0.apply_transform(Ry(ry))
    node0.apply_transform(Rz(rz))

    node1.apply_transform(Rx(rx) @ Ry(ry) @ Rz(rz))

    node2.apply_transform(TR(0, 0, 0, rx, ry, rz))

    assert np.allclose(node0.transform, node1.transform, rtol=1e-5, atol=1e-8)
    assert np.allclose(node0.transform, node2.transform, rtol=1e-5, atol=1e-8)

    print(f"Test XYZ {i+1}: rx={rx:.2f}, ry={ry:.2f}, rz={rz:.2f}")

def run_test_random_orientations():
    world = World3D()
    node0 = Node3D(world)
    node1 = Node3D(world)

    # random angles
    ra = np.random.uniform(-180, 180)
    rb = np.random.uniform(-180, 180)
    rc = np.random.uniform(-180, 180)
    # random rotation axes
    rat = np.random.randint(0, 3)
    rbt = np.random.randint(0, 3)
    rct = np.random.randint(0, 3)

    rot_fcns = {
        0: Rx,
        1: Ry,
        2: Rz
    }

    # apply rotations to node0
    node0.apply_transform(rot_fcns[rat](ra))
    node0.apply_transform(rot_fcns[rbt](rb))
    node0.apply_transform(rot_fcns[rct](rc))
    # apply rotations to node1
    node1.apply_transform(rot_fcns[rat](ra) @ rot_fcns[rbt](rb) @ rot_fcns[rct](rc))

    assert np.allclose(node0.transform, node1.transform, rtol=1e-5, atol=1e-8)

    print(f"Test random {i+1}: ra={ra:.2f}, rb={rb:.2f}, rc={rc:.2f}")


if __name__ == "__main__":
    for i in range(1000):
        run_test_XYZ()
    for i in range(1000):
        run_test_random_orientations()
    print("All tests passed!")
    input("Press [enter] to exit.")
    