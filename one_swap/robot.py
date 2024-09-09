import sys
import socket
import fcntl, os
import errno
from pathlib import Path as P
sys.path.append(str(P(__file__).absolute().parent.parent))
from time import sleep
import numpy as np
from matplotlib.path import Path
from scipy.spatial import Voronoi
from scipy.spatial._qhull import QhullError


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
    except QhullError:
        return float("inf")
    # fig = voronoi_plot_2d(vor, env=domain)
    # plt.show()
    regions, vertices = limit_voronoi_to_domain(vor, domain)
    # visulizae_voronoi_partitions(vor, regions, vertices)
    region = regions[0]
    partition = vertices[region]
    total_cost = integrate_over_polygon(
        get_partition_cost_function(density_func, center[0], center[1]),
        partition,
    )
    return total_cost


def find_a_swap(center, neighbors, limited_candidates):
    best_cost = calculate_my_cost(center, neighbors)
    print(f"Finding a new swap for center {center}. Current cost: ", best_cost)
    for candidate in candidates:
        if any((centroids == candidate).all(axis=1)):
            continue
        # for candidate in tqdm(candidates):
        centroids_copy = centroids.copy()
        centroids_copy[i] = candidate
        cost = calculate_my_cost(centroids_copy)
        if cost < best_cost:
            print(f"Found a swap that decreases the cost from {best_cost} to {cost}")
            return True, cost, candidate
    return False, best_cost, center


def limit_candidates(all_candidates, center, neighbors):
    print(center.shape)
    print(neighbors.shape)
    vor = Voronoi(np.vstack((center, neighbors)))
    # TODO: SEE THIS LINK: https://stackoverflow.com/questions/21339448/how-to-get-list-of-points-inside-a-polygon-in-python
    x, y = np.meshgrid(np.arange(300), np.arange(300))  # make a canvas with coordinates
    x, y = x.flatten(), y.flatten()
    points = np.vstack((x, y)).T
    print(points.shape)
    region = vor.regions[vor.point_region[0]]

    p = Path(region)  # make a polygon
    print(p)
    grid = p.contains_points(points)
    print(grid)
    mask = grid.reshape(300, 300)  # now you have a mask with points inside a polygon
    return all_candidates[mask]


def move_to(new_loc):
    pass


# GATEWAY = "127.0.0.1"
# s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# s.connect((GATEWAY, 9999))
# fcntl.fcntl(s, fcntl.F_SETFL, os.O_NONBLOCK)

all_candidates = get_candidates_set(domain, 0.01)
print(all_candidates)
a = 1
c = 0.1
lc = limit_candidates(all_candidates,
    np.array([a / 2, a / 2]).reshape(1,2), np.array([[a, a], [3 * a / 2, a / 10]])
)
print(lc)
exit()

# TODO: Block non-blocking: https://stackoverflow.com/questions/16745409/what-does-pythons-socket-recv-return-for-non-blocking-sockets-if-no-data-is-r
if __name__ == "__main__":
    rid = 0
    current_moving = 0
    my_turn = rid == current_moving
    while True:
        try:
            msg = s.recv(4096)
        except socket.error as e:
            err = e.args[0]
            if err == errno.EAGAIN or err == errno.EWOULDBLOCK:
                sleep(1)
                print("No data available")
                msg = "NO_DATA"
            else:
                # a "real" error occurred
                print("ERROR: ", e)
                sys.exit(1)

        if msg == "NO_DATA":
            # move?
            pass
        elif msg == "NEXT_ROBOT":
            current_moving += 1
            continue
        elif msg == "CAN_YOU_HELP":
            pass

        if my_turn:
            info = get_info()
            loc = info.loc
            neighbors = info.n
            limited_candidates = limit_candidates(all_candidates, loc, neighbors)
            success, cost, new_center = find_a_swap(loc, neighbors, limited_candidates)
            if success:
                move_to(new_center)

            send_next_signal()  # my_turn=False
