import sys
import socket
import fcntl, os
import errno
from pathlib import Path as P
from time import time

sys.path.append(str(P(__file__).absolute().parent.parent))
from time import sleep
import numpy as np
from matplotlib.path import Path
from scipy.spatial import Voronoi
# from scipy.spatial._qhull import QhullError


from lloyds.voronoi_diagram import (
    limit_voronoi_to_domain,
    visulizae_voronoi_partitions,
)
from lloyds.integrate_over_polygon import integrate_over_polygon
from centralized import get_partition_cost_function, get_candidates_set
from examples.example_extremely_bad import domain, density_func


def calculate_my_cost(center, neighbors):
    try:
        vor = Voronoi(np.vstack((center, neighbors)))
    # except QhullError:
    except Exception as e:
        return float("inf")
    # fig = voronoi_plot_2d(vor, env=domain)
    # plt.show()
    regions, vertices = limit_voronoi_to_domain(vor, domain)
    # visulizae_voronoi_partitions(vor, regions, vertices)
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
        # for candidate in tqdm(candidates):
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

    # TODO: SEE THIS LINK: https://stackoverflow.com/questions/21339448/how-to-get-list-of-points-inside-a-polygon-in-python
    region = regions[0]
    partition = vertices[region]

    # TODO: Compare this lib with shapely, and also consider many other places that I have used .contains() .
    p = Path(partition)  # make a polygon
    mask = p.contains_points(all_candidates)
    return all_candidates[mask]


def move_to(new_loc):
    pass


# GATEWAY = "127.0.0.1"
# s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# s.connect((GATEWAY, 9999))
# fcntl.fcntl(s, fcntl.F_SETFL, os.O_NONBLOCK)
t = time()
all_candidates = get_candidates_set(domain, 0.01)
print("time to get all candidates: ", time() - t)

a = 1.
c = 0.1

# TODO: Block non-blocking: https://stackoverflow.com/questions/16745409/what-does-pythons-socket-recv-return-for-non-blocking-sockets-if-no-data-is-r
if __name__ == "__main__":
    loc = np.array([a / 2, a / 2]).reshape(1, 2) / 10
    neighbors = np.array([[a, a], [3 * a / 2, a / 10]]) / 10
    limited_candidates = limit_candidates(all_candidates, loc, neighbors)
    print("time to limit all candidates: ", time() - t)
    t = time()
    success, cost, new_center = find_a_swap(loc, neighbors, limited_candidates)
    print("time to find a swap: ", time() - t)
    # if success:
    #     move_to(new_center)

    # send_next_signal()  # my_turn=False
