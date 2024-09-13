import numpy as np
from scipy.stats import multivariate_normal
from shapely.geometry import Polygon
import sys
from pathlib import Path
from time import time

sys.path.append(str(Path(__file__).absolute().parent.parent))
from lloyds.Lloyds_control import lloyds_method_continuous

np.random.seed(0)


def create_ball_density(cx, cy, sigma):
    def ball_density(y, x):
        # t = time()
        dist = (y - cy) ** 2 + (x - cx) ** 2
        # print("t1", time()-t)
        # t = time()
        density = (dist - sigma**2) ** 2
        # print("t2", time()-t)
        # t = time()
        if isinstance(density, float):
            if dist <= sigma**2:
                # print("t3", time()-t)
                return density
            # print("t4", time()-t)
            return 0
        # print("t5", time()-t)
        density[dist > sigma**2] = 0
        return density

    return ball_density


def density_func(y, x):
    # t = time()
    temp = (pdf1(y, x) + pdf2(y, x) + pdf3(y, x) + pdf4(y, x)) / 4
    # print("tot for dens: ", time()-t)
    return temp


r = 10
a = 1.0 / r
c = 0.15 / r
sigma = 0.1 / r
margin = 0.05 / r
shift_x = 0.3 / r
shift_y = 1.2 / r

pdf1 = create_ball_density(0 + shift_x, 0 + shift_y, sigma)
pdf2 = create_ball_density(a + shift_x, a + shift_y, sigma)
pdf3 = create_ball_density(a + 2 * c + shift_x, a + shift_y, sigma)
pdf4 = create_ball_density(2 * (a + c) + shift_x, 0 + shift_y, sigma)

min_x, max_x = 0 - sigma - margin + shift_x, 2 * a + 2 * c + sigma + margin + shift_x
min_y, max_y = 0 - sigma - margin + shift_y, a + 2 * sigma + margin + shift_y

domain = Polygon([[min_x, min_y], [min_x, max_y], [max_x, max_y], [max_x, min_y]])
num_clusters = 4

# e = np.random.normal(0, 5)

noise = 0.0
centroids = (
    np.array([[a + c, 0], [a, a], [a + 2 * c, a]])
    + np.array([shift_x, shift_y])
    + np.random.normal(0, noise / r, (3, 2))
)

if __name__ == "__main__":
    centroids = lloyds_method_continuous(
        density_func, num_clusters, domain, max_iterations=20, centroids=centroids
    )

    print("Final Centroids:")
    print(centroids)
