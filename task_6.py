import numpy as np
from pyvtk import PolyData, VtkData

sqrt3 = np.sqrt(3.0)

A = (0.0,         0.0,            0.0)
B = (1.0,         0.0,            0.0)
C = (0.5,         sqrt3/2.0,      0.0)
D = (0.5,         sqrt3/6.0,      np.sqrt(2.0/3.0))

points = [A, B, C, D]

triangles = [
    (0, 1, 2),
    (0, 1, 3),
    (0, 2, 3),
    (1, 2, 3),
]

structure = PolyData(points=points, polygons=triangles)
vtk = VtkData(structure)
vtk.tofile('pyramid', 'ascii')
print("Файл pyramid.vtk сохранён.")

from itertools import combinations
def dist(p, q): return float(np.linalg.norm(np.array(p)-np.array(q)))
edges = {(i, j): dist(points[i], points[j]) for i, j in combinations(range(4), 2)}
print("Длины рёбер:", {k: round(v, 6) for k, v in edges.items()})