import sys
from pathlib import Path

sys.path.append(str(Path(__file__).absolute().parent.parent))

import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial import Voronoi

from lloyds.integrate_over_polygon import integrate_over_polygon
from lloyds.visualization import (
    visualize_density_function,
    voronoi_plot_2d,
)
from lloyds.voronoi_diagram import (
    limit_voronoi_to_domain,
    visulizae_voronoi_partitions,
)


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
    domain,
    delta_t=1,
    k_prop=0.2,
    ax=None,
    show=True,
):
    print("Iteration: ", iteration)
    if ax is None:
        fig, ax = plt.subplots()

    vor = Voronoi(centroids)
    regions, vertices = limit_voronoi_to_domain(vor, domain)

    new_centroids = []

    for _, region in enumerate(regions):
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
    controls = -1 * k_prop * (centroids - np.array(new_centroids))
    new_centroids = centroids + controls * delta_t

    voronoi_plot_2d(vor, ax, domain)
    visualize_density_function(density_func, domain, ax=ax, show=False)
    ax.scatter(
        new_centroids[:, 0],
        new_centroids[:, 1],
        c="blue",
        marker="x",
        label="Iteration {}".format(iteration + 1),
    )

    if show:
        fig.legend()
        plt.show()

    return new_centroids


def lloyds_method_continuous(
    density_func, num_clusters, domain, centroids=None, max_iterations=100
):
    if centroids is None:
        centroids = np.random.uniform(
            domain.bounds[:2], domain.bounds[2:], size=(num_clusters, 2)
        )

    for iteration in range(max_iterations):
        centroids = one_iteration(
            iteration, centroids, density_func, domain, show=True, k_prop=1
        )

    return centroids


if __name__ == "__main__":
    from examples.example_extremely_bad import (
        density_func,
        num_clusters,
        domain,
        centroids,
    )

    centroids = lloyds_method_continuous(
        density_func, num_clusters, domain, centroids, max_iterations=20
    )

    print("Final Centroids:")
    print(centroids)
