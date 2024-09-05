import sys
from pathlib import Path

sys.path.append(str(Path(__file__).absolute().parent.parent))

import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial import Voronoi
from shapely.geometry import Polygon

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


def one_iteration(
    iteration,
    centroids,
    density_func,
    environment,
    delta_t=1,
    k_prop=0.2,
    ax=None,
    show=True,
):
    print("Iteration: ", iteration)
    if ax is None:
        fig, ax = plt.subplots()

    vor = Voronoi(centroids)
    regions, vertices = limit_voronoi_to_environment(vor, environment)

    new_centroids = []

    for i, region in enumerate(regions):
        # print("Calculating next location for robot ", i, "= ", centroids[i])
        partition = vertices[region]
        # print("over partition: ", partition)
        # Can pass density function as np arrays like visualize function
        M = integrate_over_polygon(density_func, partition)
        xp = integrate_over_polygon(get_center_function(density_func), partition) / M
        yp = (
            integrate_over_polygon(
                get_center_function(density_func, X=False), partition
            )
            / M
        )
        new_centroids.append([xp, yp])
    # print("-------------", time()-t)
    controls = -1 * k_prop * (centroids - np.array(new_centroids))
    new_centroids = centroids + controls * delta_t

    voronoi_plot_2d(vor, ax, environment)
    visualize_density_function(density_func, environment, ax=ax, show=False)
    ax.scatter(
        new_centroids[:, 0],
        new_centroids[:, 1],
        c="blue",
        marker="x",
        label=f"Iteration {iteration + 1}",
    )

    # ax.quiver(
    #     *centroids.T,
    #     new_centroids[:, 0] - centroids[:, 0],
    #     new_centroids[:, 1] - centroids[:, 1],
    #     # color=["r", "b", "g"],
    #     scale=5,
    # )
    if show:
        print("Showing: ")
        fig.legend()
        plt.show()

    return new_centroids
    # # Check for convergence
    # if np.allclose(centroids, new_centroids):
    #     break

    # centroids = new_centroids


def lloyds_method_continuous(
    density_func, num_clusters, environment: Polygon, centroids=None, max_iterations=100
):
    print(environment.bounds[1])
    if centroids is None:
        centroids = np.random.uniform(
            environment.bounds[:2], environment.bounds[2:], size=(num_clusters, 2)
        )
        print(centroids)
        # centroids = np.array([[0.1, 0.1], [0.5, 0.3], [0.4, 0.8]])

    for iteration in range(max_iterations):
        # robots = one_iteration(
        #     iteration,
        #     robots,
        #     density_func,
        #     environment,
        #     delta_t=1 / time_discretization,
        #     k_prop=5,
        # )
        centroids = one_iteration(
            iteration, centroids, density_func, environment, show=True, k_prop=1
        )

    return centroids


if __name__ == "__main__":
    from examples.example_extremely_bad import density_func, num_clusters, environment, centroids
    # from examples.example1 import density_func, num_clusters, environment

    centroids = lloyds_method_continuous(
        density_func, num_clusters, environment, centroids, max_iterations=20
    )

    print("Final Centroids:")
    print(centroids)
