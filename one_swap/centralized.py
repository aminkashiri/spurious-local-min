import sys

from pathlib import Path
import itertools

# from tqdm import tqdm
from time import time

# from scipy.spatial._qhull import QhullError

# from scipy.spatial import Voronoi, voronoi_plot_2d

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
    limit_voronoi_to_domain,
    visulizae_voronoi_partitions,
)

from examples.example_extremely_bad import (
    density_func,
    num_clusters,
    domain,
    centroids,
    margin,
)


# def get_cost_function(center, density_func):
#     def func(x, y):
#         return ((x - center[0]) ** 2 + (y - center[1]) ** 2) * density_func(x, y)

#     return func
from multiprocess import Pool

pool = Pool(16)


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
    candidates,
    delta_t=1,
    k_prop=0.2,
    ax=None,
    show=True,
):
    print("Iteration: ", iteration)
    def get_partition_cost_function(density_func, cx, cy):
        def func(y, x):
            return ((x - cx) ** 2 + (y - cy) ** 2) * density_func(y, x)

        return func


    def calculate_cost(centroids):
        # print("----------- in calculate cost, centroids: ", centroids)
        # t = time()
        try:
            vor = Voronoi(centroids)
        # TODO: Except only works in python3. Have to find a better way to handle this in python2.
        #! Warning: The code is note working properly using the changed line. It might cause errrors.
        # except QhullError:
        except Exception as e:
            # print(e)
            return float("inf")
        # print("t1: ", time()-t)
        # t = time()
        # fig = voronoi_plot_2d(vor, env=domain)
        # plt.show()
        regions, vertices = limit_voronoi_to_domain(vor, domain)
        # print("t2: ", time()-t)
        # t = time()
        # visulizae_voronoi_partitions(vor, regions, vertices)
        total_cost = 0
        for i, region in enumerate(regions):
            center = centroids[i]
            partition = vertices[region]
            total_cost += integrate_over_polygon(
                get_partition_cost_function(density_func, center[0], center[1]),
                partition,
            )
        # print("t3: ", time()-t)
        return total_cost

    def find_best_swap_multi_threaded():
        current_cost = calculate_cost(centroids)
        result = pool.map_async(
            find_best_swap_util, itertools.product(range(len(centroids)), candidates)
        )
        result = result.get()
        # pool.join()
        best_cost, best_candidates = min(result, key=lambda t: t[0])
        if best_cost < current_cost:
            return True, best_cost, best_candidates
        return False, current_cost, centroids

    def find_best_swap_util(args):
        i = args[0]
        candidate = np.array(args[1])
        if any((centroids == candidate).all(axis=1)):
            return 10000, None

        centroids_copy = centroids.copy()
        centroids_copy[i] = candidate
        cost = calculate_cost(centroids_copy)
        return cost, centroids_copy

    def find_best_swap():
        found = False
        best_cost = calculate_cost(centroids)
        best_centroids = centroids.copy()
        # print(f"Finding a new swap. Current cost: ", best_cost)
        for i, p1 in enumerate(centroids):
            # print(f"Trying to swap center {i}, {p1}")
            for candidate in candidates:
                if any((centroids == candidate).all(axis=1)):
                    continue
                # for candidate in tqdm(candidates):
                centroids_copy = centroids.copy()
                centroids_copy[i] = candidate
                cost = calculate_cost(centroids_copy)
                if cost < best_cost:
                    # print(
                    #     "Found a swap that decreases the cost from {} to {}".format(
                    #         best_cost, cost
                    #     )
                    # )
                    best_cost = cost
                    best_centroids = centroids_copy.copy()
                    found = True
                    continue
        if found:
            return True, best_cost, best_centroids
        return False, best_cost, centroids

    def find_a_swap():
        best_cost = calculate_cost(centroids)
        # print(f"Finding a new swap. Current cost: ", best_cost)
        for i, p1 in enumerate(centroids):
            # print(f"Trying to swap center {i}, {p1}")
            for candidate in candidates:
                if any((centroids == candidate).all(axis=1)):
                    continue
                # for candidate in tqdm(candidates):
                centroids_copy = centroids.copy()
                centroids_copy[i] = candidate
                cost = calculate_cost(centroids_copy)
                if cost < best_cost:
                    print(
                        "Found a swap that decreases the cost from {} to {}".format(
                            best_cost, cost
                        )
                    )
                    return True, cost, centroids_copy
        return False, best_cost, centroids

    # success, cost, new_centroids = find_a_swap()
    # success, cost, new_centroids = find_best_swap()
    success, cost, new_centroids = find_best_swap_multi_threaded()

    print("Found a new swap: ", new_centroids)

    # controls = -1 * k_prop * (centroids - np.array(new_centroids))
    # new_centroids = centroids + controls * delta_t

    if show:
        if ax is None:
            fig, ax = plt.subplots()
        vor = Voronoi(centroids)
        regions, vertices = limit_voronoi_to_domain(vor, domain)
        voronoi_plot_2d(vor, ax, domain)
        # visulizae_voronoi_partitions(vor, regions, vertices)
        visualize_density_function(density_func, domain, ax=ax, show=False)
        ax.scatter(
            new_centroids[:, 0],
            new_centroids[:, 1],
            c="blue",
            marker="x",
            label="Iteration {}".format(iteration + 1),
        )
        print("Showing: ")
        fig.legend()
        plt.show()

    return success, new_centroids
    # # Check for convergence
    # if np.allclose(centroids, new_centroids):
    #     break

    # centroids = new_centroids


def one_swap(
    density_func,
    num_clusters,
    domain,
    candidates,
    max_iterations=100,
    centroids=None,
):
    print(domain.bounds[1])
    if centroids is None:
        centroids = np.random.uniform(
            domain.bounds[:2], domain.bounds[2:], size=(num_clusters, 2)
        )
        print(centroids)
        # centroids = np.array([[0.1, 0.1], [0.5, 0.3], [0.4, 0.8]])

    for iteration in range(max_iterations):
        t = time()
        success, centroids = one_iteration(
            iteration,
            centroids,
            density_func,
            domain,
            candidates,
            show=False,
            k_prop=1,
        )
        print("Iteration time: ", time() - t)
        if not success:
            break

    return centroids


def get_candidates_set(environemnt, e):
    # NOTE: Margins are not part of candidate set
    min_x, min_y = environemnt.bounds[:2]
    max_x, max_y = environemnt.bounds[2:]
    min_x += margin
    max_x -= margin
    min_y += margin
    max_y -= margin

    count_x = (max_x - min_x) / e
    count_y = (max_y - min_y) / e

    candidates = np.mgrid[0:count_x, 0:count_y].T.reshape(-1, 2) * e
    candidates[:, 0] += min_x
    candidates[:, 1] += min_y
    return candidates


# def precalculate_density_func(density_func, candidate_set):
#     for

if __name__ == "__main__":
    candidates = get_candidates_set(domain, 0.02)

    # faster_density_func= precalculate_density_func(density_func)

    t = time()
    centroids = one_swap(
        density_func,
        num_clusters,
        domain,
        candidates,
        centroids=centroids,
        max_iterations=20,
    )
    pool.close()
    print("Time: ", time() - t)

    print("Final Centroids:")
    print(centroids)
