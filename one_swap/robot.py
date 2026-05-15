import sys
from pathlib import Path as P
from time import time

sys.path.append(str(P(__file__).absolute().parent.parent))
import numpy as np
from matplotlib.path import Path
from scipy.spatial import Voronoi


from lloyds.voronoi_diagram import limit_voronoi_to_domain
from lloyds.integrate_over_polygon import integrate_over_polygon
from centralized import get_partition_cost_function, get_candidates_set
from examples.example_extremely_bad import domain, density_func


def calculate_my_cost(center, neighbors):
    try:
        vor = Voronoi(np.vstack((center, neighbors)))
    except Exception:
        return float("inf")
    regions, vertices = limit_voronoi_to_domain(vor, domain)
    region = regions[0]
    partition = vertices[region]
    total_cost = integrate_over_polygon(
        get_partition_cost_function(density_func, center[0][0], center[0][1]),
        partition,
    )
    return total_cost

def find_a_swap(center, neighbors, limited_candidates):
    best_cost = calculate_my_cost(center, neighbors)
    centroids = np.vstack((center, neighbors))
    print("Finding a new swap for center", center, ". Current cost: ", best_cost)
    for candidate in limited_candidates:
        if any((centroids == candidate).all(axis=1)):
            continue
        centroids_copy = centroids.copy()
        centroids_copy[0] = candidate
        cost = calculate_my_cost(center, neighbors)
        if cost < best_cost:
            print(
                "Found a swap that decreases the cost from {} to {}".format(
                    best_cost, cost
                )
            )
            return True, cost, candidate
    return False, best_cost, center


def limit_candidates(all_candidates, center, neighbors):
    vor = Voronoi(np.vstack((center, neighbors)))
    regions, vertices = limit_voronoi_to_domain(vor, domain)

    region = regions[0]
    partition = vertices[region]

    p = Path(partition)
    mask = p.contains_points(all_candidates)
    return all_candidates[mask]


def move_to(new_loc):
    pass


t = time()
all_candidates = get_candidates_set(domain, 0.01)
print("time to get all candidates: ", time() - t)

a = 1.
c = 0.1

if __name__ == "__main__":
    loc = np.array([a / 2, a / 2]).reshape(1, 2) / 10
    neighbors = np.array([[a, a], [3 * a / 2, a / 10]]) / 10
    limited_candidates = limit_candidates(all_candidates, loc, neighbors)
    print("time to limit all candidates: ", time() - t)
    t = time()
    success, cost, new_center = find_a_swap(loc, neighbors, limited_candidates)
    print("time to find a swap: ", time() - t)
