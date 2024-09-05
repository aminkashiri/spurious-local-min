import numpy as np
from scipy.stats import multivariate_normal
from shapely.geometry import Polygon
from lloyds.Lloyds_control import lloyds_method_continuous

np.random.seed(0)
covariance = np.eye(2) / 4
pdf1 = multivariate_normal(mean=[0, 0], cov=covariance).pdf
pdf2 = multivariate_normal(mean=[3, 0], cov=covariance).pdf
pdf3 = multivariate_normal(mean=[0, 2], cov=covariance).pdf

def density_func(y, x):
    if isinstance(y, float):
        if y < max_y and y > min_y and x < max_x and x > min_x:
            X = np.dstack((x, y))
            Z = 1 / 3 * pdf1(X) + 1 / 3 * pdf2(X) + 1 / 3 * pdf3(X)
            return Z
        return 0
    else:
        X = np.dstack((x, y))
        Z = 1 / 3 * pdf1(X) + 1 / 3 * pdf2(X) + 1 / 3 * pdf3(X)
        Z[X[:, :, 0] > max_x] = 0
        Z[X[:, :, 0] < min_x] = 0
        Z[X[:, :, 1] > max_y] = 0
        Z[X[:, :, 1] < min_y] = 0
        return Z

min_x, max_x = 0, 3
min_y, max_y = 0, 4

environment = Polygon(
    [[min_x, min_y], [min_x, max_y], [max_x, max_y], [max_x, min_y]]
)
num_clusters = 4

if __name__ == "__main__":
    centroids = lloyds_method_continuous(
        density_func, num_clusters, environment, max_iterations=20
    )

    print("Final Centroids:")
    print(centroids)
