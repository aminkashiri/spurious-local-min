import sys
from pathlib import Path

sys.path.append(str(Path(__file__).absolute().parent.parent))

import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial import Voronoi
from shapely.geometry import Polygon
from scipy.stats import multivariate_normal
from lloyds.integrate_over_polygon import integrate_over_polygon
from lloyds.visualization import (
    visualize_density_function,
    voronoi_plot_2d,
)
from lloyds.voronoi_diagram import (
    limit_voronoi_to_environment,
    visulizae_voronoi_partitions,
)


# def get_cost_function(center, density_func):
#     def func(x, y):
#         return ((x - center[0]) ** 2 + (y - center[1]) ** 2) * density_func(x, y)

#     return func


def get_center_function(density_func, X=True):
    def func(y, x):
        if X:
            return x * density_func(y, x)
        return y * density_func(y, x)

    return func


def one_iteration(iteration, centroids, density_func, environment):
    print("Iteration: ", iteration)

    vor = Voronoi(centroids)
    print("Before limi")
    regions, vertices = limit_voronoi_to_environment(vor, environment)
    print("After limi")

    new_centroids = []

    for i, region in enumerate(regions):
        print(
            "Calculating next location for robot ",
            i,
            "= ",
            centroids[i],  # , vor.points[i]
        )
        partition = vertices[region]
        M = integrate_over_polygon(density_func, partition)
        xp = integrate_over_polygon(get_center_function(density_func), partition) / M
        yp = (
            integrate_over_polygon(
                get_center_function(density_func, X=False), partition
            )
            / M
        )
        new_centroids.append([xp, yp])

    new_centroids = np.array(new_centroids)

    fig, ax = plt.subplots()
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlim((environment.bounds[0], environment.bounds[2]))
    ax.set_ylim((environment.bounds[1], environment.bounds[3]))
    from visualization import voronoi_plot_2d

    voronoi_plot_2d(vor, ax, environment)
    # visualize_density_function(density_func, environment, ax=ax, show=False)
    ax.scatter(
        new_centroids[:, 0],
        new_centroids[:, 1],
        c="blue",
        marker="x",
        label=f"Iteration {iteration + 1}",
    )

    ax.quiver(
        *centroids.T,
        new_centroids[:, 0] - centroids[:, 0],
        new_centroids[:, 1] - centroids[:, 1],
        color=["r", "b", "g"],
        scale=5,
    )
    plt.legend()
    plt.show()

    return new_centroids
    # # Check for convergence
    # if np.allclose(centroids, new_centroids):
    #     break

    # centroids = new_centroids


def lloyds_method_continuous(
    density_func, num_clusters, environment, max_iterations=100
):
    # Sample initial centroids randomly from the domain
    centroids = np.random.uniform(
        (environment.bounds[0], environment.bounds[1]),
        (environment.bounds[2], environment.bounds[3]),
        size=(num_clusters, 2),
    )
    # centroids = np.array([[0.1, 0.1], [0.5, 0.3], [0.4, 0.8]])

    for iteration in range(max_iterations):
        centroids = one_iteration(iteration, centroids, density_func, environment)

    return centroids


if __name__ == "__main__":
    # covariance = np.eye(2) / 4
    # pdf1 = multivariate_normal(mean=[0, 0], cov=covariance).pdf
    # pdf2 = multivariate_normal(mean=[3, 0], cov=covariance).pdf
    # pdf3 = multivariate_normal(mean=[0, 2], cov=covariance).pdf

    # def density_func(y, x):
    #     X = np.dstack((x, y))
    #     return 1 / 3 * pdf1(X) + 1 / 3 * pdf2(X) + 1 / 3 * pdf3(X)

    a = 5

    def density_func(y, x):
        if y < max_y and y > min_y and x < max_x and x > min_x:
            return 1 / a**2
        return 0

    min_x, max_x = 0, 3
    min_y, max_y = 0, 4

    environment = Polygon(
        [[min_x, min_y], [min_x, max_y], [max_x, max_y], [max_x, min_y]]
    )

    num_clusters = 18

    centroids = lloyds_method_continuous(
        density_func, num_clusters, environment, max_iterations=10
    )

    print("Final Centroids:")
    print(centroids)
