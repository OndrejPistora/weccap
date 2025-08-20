import pytransform3d.transformations as pytr
import pytransform3d.rotations as pyr
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from pyrr import Quaternion, Matrix33, Matrix44, Vector3
import matplotlib.pyplot as plt

def rad(deg):
    return np.deg2rad(deg)

def draw_plt(sleep = 0.001):
    plt.draw()
    plt.pause(sleep)

class Node3D():

    def __init__(self, parent):
        if parent is not None:
            parent.add_child(self)
        self.transform = np.eye(4)
        self.world_transform = None
        self.children = []
        # self.world = parent.world if parent else None

    def add_child(self, child):
        self.children.append(child)

    def apply_transform(self, matrix44):
        """intrinsic, apply to existing transform between parent and self"""
        self.transform = pytr.concat(matrix44, self.transform)  # concat is extrinsic

    def apply_transform_extrinsic(self, matrix44):
        """extrinsic, apply to existing transform between parent and self"""
        self.transform = pytr.concat(self.transform, matrix44)  # concat is extrinsic

    def set_transform(self, matrix44):
        """set the transform between parent and self"""
        self.transform = matrix44

    def update(self, parent_matrix44 = np.eye(4)):
        """update the world transform of this node and its children recursively"""
        self.world_transform = pytr.concat(self.transform, parent_matrix44)  # concat is extrinsic
        self.start_trsf = self.transform
        for child in self.children:
            child.update(self.world_transform)

    def _update_animation(self, t, parent_matrix44 = np.eye(4)):
        anim_pq = pytr.pq_slerp(pytr.pq_from_transform(self.start_trsf), pytr.pq_from_transform(self.transform), t)
        anim_transform = pytr.transform_from_pq(anim_pq)
        self.world_transform = pytr.concat(anim_transform, parent_matrix44)  # concat is extrinsic
        for child in self.children:
            child._update_animation(t, self.world_transform)

    def _add_to_axes(self, ax):
        for child in self.children:
            child._add_to_axes(ax)

class World3D(Node3D):
        
    def __init__(self):
        super().__init__(None)

    def animate(self, seconds=2, fps=25):
        num_steps = max(1, int(round(seconds * fps)))
        for t in np.linspace(0, 1, num_steps):
            self._update_animation(t)
            self.project()
            plt.draw()
            plt.pause(1/fps)
        self.update()

    def project(self):
        for cam, axc in zip(self.cameras, self.camera_axes2d):
            cam.project(axc, self.cubes)

    def add_to_axes(self, ax):
        for child in self.children:
            child._add_to_axes(ax)

class Poly3D():

    def __init__(self, parent, vertices, edges_indicies):
        """edges is a list of lists of indexes of vertices"""
        parent.add_child(self)
        self.vertices = vertices
        self.world_vertices = vertices
        self.edges_indicies = edges_indicies

        edges = [[self.world_vertices[i] for i in edge_indicies] for edge_indicies in edges_indicies]
        self.poly = Poly3DCollection(edges, alpha=.8, linewidths=1, edgecolors='r')

    def update(self, parent_matrix44):
        self.world_vertices = pytr.transform(parent_matrix44, pytr.vectors_to_points(self.vertices))
        # drop added ones
        self.world_vertices = [v[0:3] for v in self.world_vertices]
        edges = [[self.world_vertices[i] for i in edge_indicies] for edge_indicies in self.edges_indicies]
        # self.poly = Poly3DCollection(edges, alpha=.8, linewidths=1, edgecolors='r')
        self.poly.set_verts(edges)
    
    def _add_to_axes(self, ax):
        ax.add_collection3d(self.poly)

    def _update_animation(self, _, parent_matrix44):
        self.update(parent_matrix44)

class Camera3D(Node3D):
    def __init__(self, parent, hfov=60, aspect=4/3):
        super().__init__(parent)
        self.hfov = np.radians(hfov)
        self.vfov = np.radians(hfov / aspect)
        self.aspect = aspect

    def add_to_axes(self, ax):
        # Visualize a camera frustum as lines in 3D space
        # NOTE: using hfov for frustum visualization, and frustum at z=1
        fov = self.hfov
        far = 1.0
        w = np.tan(fov / 2) * far
        h = w / self.aspect

        points = np.array([
            [0, 0, 0],  # camera origin
            [-w, -h, far],
            [ w, -h, far],
            [ w,  h, far],
            [-w,  h, far]
        ])

        lines = [
            (0, 1), (0, 2), (0, 3), (0, 4),  # lines from origin
            (1, 2), (2, 3), (3, 4), (4, 1)   # box
        ]

        points *= 1  # scale down the camera frustum
        points_h = np.hstack([points, np.ones((5, 1))])
        transformed = (self.transform @ points_h.T).T[:, :3]

        for i, j in lines:
            ax.plot(
                [transformed[i, 0], transformed[j, 0]],
                [transformed[i, 1], transformed[j, 1]],
                [transformed[i, 2], transformed[j, 2]],
                color="cyan"
            )

    def project_point(self, point_world):
        """
        Project a 3D point in world space to 2D image coordinates (normalized)
        """
        # Convert to camera space
        point_world_h = np.append(point_world, 1.0)
        camera_transform_inv = np.linalg.inv(self.world_transform)
        point_camera_h = camera_transform_inv @ point_world_h
        x, y, z = point_camera_h[:3]

        if z <= 0:
            return None  # Behind the camera

        # Pinhole projection (normalized)
        x_proj = x / z
        y_proj = y / z

        return np.array([x_proj, y_proj])
    
    def project(self, axc, cubes):
        """
        Project 3D cubes to 2D image coordinates and plot them on the given axes.
        """
        # clear
        for line in axc.lines:
            line.remove()

        for cube in cubes:
            for vertex in cube.world_vertices:
                proj = self.project_point(vertex)
                if proj is not None:
                    axc.plot(proj[0], proj[1], 'ro')


# class Quivers():
#     def __init__(self, length=1, label=None):

#         quiver(, color='r', arrow_length_ratio=length)
#         quiver(*origin, *y_axis, color='g', arrow_length_ratio=length)
#         quiver(*origin, *z_axis, color='b', arrow_length_ratio=length)

#         if label:
#             ax.text(*origin, label, fontsize=8)

#     def update

class Cube(Poly3D):
    def __init__(self, parent, size):
        size = size/2
        super().__init__(
            parent,
            [Vector3([size, size, size]),Vector3([size, size, -size]),Vector3([size, -size, -size]),Vector3([size, -size, size]),Vector3([-size, size, size]),Vector3([-size, size, -size]),Vector3([-size, -size, -size]),Vector3([-size, -size, size])],
            # right X+ ; left X- ; back Y+ ; front Y- ; top Z+ ; bottom Z-
            [[0, 1, 2, 3],[4, 5, 6, 7],[0, 1, 5, 4],[2, 3, 7, 6],[4, 7, 3, 0],[1, 2, 6, 5]]) 
        self.poly.set_facecolor([
            [1, 0, 0],[0, .5, .5],[0, 1, 0],[.5, 0, .5],[0, 0, 1],[.5, .5, 0]])

def Tx(x):
    return pytr.transform_from(np.eye(3), [x, 0, 0])

def Ty(y):
    return pytr.transform_from(np.eye(3), [0, y, 0])

def Tz(z):
    return pytr.transform_from(np.eye(3), [0, 0, z])

def T(x, y, z):
    return pytr.transform_from(np.eye(3), [x, y, z])

def Rx(rx):
    rot = pyr.matrix_from_euler([rad(rx), 0, 0], 0, 1, 2, extrinsic=False)
    return pytr.transform_from(rot, np.zeros(3))

def Ry(ry):
    rot = pyr.matrix_from_euler([0, rad(ry), 0], 0, 1, 2, extrinsic=False)
    return pytr.transform_from(rot, np.zeros(3))

def Rz(rz):
    rot = pyr.matrix_from_euler([0, 0, rad(rz)], 0, 1, 2, extrinsic=False)
    return pytr.transform_from(rot, np.zeros(3))

def R(rx, ry, rz):
    rot = pyr.matrix_from_euler([rad(rx), rad(ry), rad(rz)], 0, 1, 2, extrinsic=False)
    return pytr.transform_from(rot, np.zeros(3))

def TR(x, y, z, rx, ry, rz):
    rot = pyr.matrix_from_euler([rad(rx), rad(ry), rad(rz)], 0, 1, 2, extrinsic=False)
    return pytr.transform_from(rot, [x, y, z])

if __name__ == "__main__":
    

    # Create the figure and 3D axes
    fig = plt.figure()
    ax = fig.add_subplot(111, projection='3d')
    ax.set_aspect('equal', adjustable='box')
    plt.ion()

    # Set initial plot limits
    size = 6/2
    ax.set_xlim([-size, size])
    ax.set_ylim([-size, size])
    ax.set_zlim([0, size*2])

    # Set labels
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')

    # Setup nodes and objects
    world = World3D()
    cube0 = Cube(world, 1.4)
    
    node1 = Node3D(world)
    cube1 = Cube(node1, 1.2)

    node2 = Node3D(node1)
    cube2 = Cube(node2, 1)
    
    # Set transformations
    # node1.set_transform(pytr.transform_from(np.eye(3), [1, 2, 3]))

    # Add to axes
    world.update()
    world.add_to_axes(ax)
    draw_plt(2)

    # Animate or update without animation
    node1.apply_transform(Tz(2))
    world.animate(2)

    node1.apply_transform(Rx(90))
    world.animate(2)

    node1.apply_transform(Tz(2))
    world.animate(2)

    node1.apply_transform(Rx(-90))
    world.animate(2)

    input("Press [enter] to exit.")
