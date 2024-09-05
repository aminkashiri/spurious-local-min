import numpy as np
from scipy.stats import multivariate_normal
from shapely.geometry import Polygon
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).absolute().parent.parent))
from lloyds.Lloyds_control import lloyds_method_continuous

np.random.seed(0)


def create_ball_density(cx, cy, sigma):
    def ball_density(y, x):
        dist = (y - cy) ** 2 + (x - cx) ** 2
        density = (dist - sigma**2) ** 2
        if isinstance(density, float):
            if dist <= sigma**2:
                return density
            return 0
        density[dist > sigma**2] = 0
        return density

    return ball_density


def density_func(y, x):
    return (
        1 / 4 * pdf1(y, x)
        + 1 / 4 * pdf2(y, x)
        + 1 / 4 * pdf3(y, x)
        + 1 / 4 * pdf4(y, x)
    )


a = 100
c = 10
sigma = 10
margin = 10

pdf1 = create_ball_density(0, 0, sigma)
pdf2 = create_ball_density(a, a, sigma)
pdf3 = create_ball_density(a + 2 * c, a, sigma)
pdf4 = create_ball_density(2 * (a + c), 0, sigma)

# print(density_func(100.,0.))
# print(density_func(200.,0.))

# exit()
min_x, max_x = 0 - sigma - margin, 2 * a + 2 * c + sigma + margin
min_y, max_y = 0 - sigma - margin, a + 2 * sigma + margin

environment = Polygon([[min_x, min_y], [min_x, max_y], [max_x, max_y], [max_x, min_y]])
print(environment.bounds)
num_clusters = 4

# e = np.random.normal(0, 5)

centroids = np.array([[a, 0], [a, a], [a, a + 2 * c]]) + np.random.normal(0, 5, (3, 2))

if __name__ == "__main__":
    centroids = lloyds_method_continuous(
        density_func, num_clusters, environment, max_iterations=20, centroids=centroids
    )

    print("Final Centroids:")
    print(centroids)
