import pyrr
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

class Cube():
    
    def __init__(self, size):
        self.matrix = pyrr.matrix44.create_identity()

        self.vertices = [
            pyrr.Vector3([1, 1, 1]),
            pyrr.Vector3([1, 1, -1]),
            pyrr.Vector3([1, -1, -1]),
            pyrr.Vector3([1, -1, 1]),
            pyrr.Vector3([-1, 1, 1]),
            pyrr.Vector3([-1, 1, -1]),
            pyrr.Vector3([-1, -1, -1]),
            pyrr.Vector3([-1, -1, 1])]

        # Define the edges that connect the vertices
        self.edges = [
            [self.vertices[j] for j in [0, 1, 2, 3]],  # right  X+
            [self.vertices[j] for j in [4, 5, 6, 7]],  # left   X-
            [self.vertices[j] for j in [0, 1, 5, 4]],  # back   Y+
            [self.vertices[j] for j in [2, 3, 7, 6]],  # front  Y-
            [self.vertices[j] for j in [4, 7, 3, 0]],  # top    Z+
            [self.vertices[j] for j in [1, 2, 6, 5]]]  # bottom Z-
        
        self.poly = Poly3DCollection(self.edges, alpha=.8, linewidths=1, edgecolors='r')
        self.poly.set_facecolor([
            [1, 0, 0],
            [0, .5, .5],
            [0, 1, 0],
            [.5, 0, .5],
            [0, 0, 1],
            [.5, .5, 0]])
        
    def transform(self, trsf: pyrr.Matrix44):
        self.matrix = self.matrix @ trsf
        # self.matrix = trsf @ self.matrix
        self.update()
        
    def set_transform(self, trsf: pyrr.Matrix44):
        self.matrix = trsf
        self.update()

    def update(self):
        trsf_edges = [[pyrr.matrix44.apply_to_vector(self.matrix, vertex) for vertex in edge] for edge in self.edges]
        self.poly.set_verts(trsf_edges)