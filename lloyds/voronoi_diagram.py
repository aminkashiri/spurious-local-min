import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial import Voronoi, voronoi_plot_2d
from shapely.geometry import Point, Polygon, LineString


def visulizae_voronoi_partitions(vor, regions, vertices):
    for region in regions:
        polygon = vertices[region]
        polygon = [p for p in polygon]
        plt.fill(*zip(*polygon), alpha=0.4)

    plt.plot(vor.points[:, 0], vor.points[:, 1], "ko")
    plt.axis("equal")

    plt.savefig("output.png")
    plt.show()


def sort_region(all_vertices, region):
    # sort region counterclockwise
    vs = np.asarray([all_vertices[v] for v in region])
    c = vs.mean(axis=0)
    angles = np.arctan2(vs[:, 1] - c[1], vs[:, 0] - c[0])
    region = np.array(region)[np.argsort(angles)]
    return region


def remove_vertices_outside_environment(vertices, new_regions, environment):
    mapping = {}
    index = 0
    to_remove = []
    for i, vertice in enumerate(vertices):
        if environment.buffer(1e-5).contains(Point(vertice)):
            mapping[i] = index
            index += 1
        else:
            to_remove.append(i)

    updated_regions = []
    for region in new_regions:
        updated_regions.append(list(set(region) - set(to_remove)))
    for region in updated_regions:
        for i in range(len(region)):
            region[i] = mapping[region[i]]
    vertices = [v for i, v in enumerate(vertices) if i not in to_remove]
    return updated_regions, vertices


def add_corners(vor, vertices, new_regions, environment):
    # Method 1 - Doesn't work for regions with more than one corner
    # new_vertice1 = all_vertices[new_region[-2]]
    # new_vertice2 = all_vertices[new_region[-1]]
    # print("Corners", corners)
    # for corner in corners:
    #     print("--- c", corner)
    #     corner = np.array(corner)
    #     if np.abs(
    #         np.dot(
    #             corner - new_vertice1,
    #             corner - new_vertice2,
    #         )
    #         < 0.001
    #     ):
    #         print(f"Adding corner{corner}")
    #         new_region.append(len(all_vertices))
    #         all_vertices.append(corner.tolist())
    # new_region = sort_region(new_region)

    # Method 2
    X, Y = environment.exterior.coords.xy
    corners = list(zip(X, Y))[:-1]

    for corner in corners:
        nearest_center = np.argmin(np.sum((vor.points - corner) ** 2, axis=1))
        # print("Corner", corner, "added to: ", nearest_center)
        new_regions[nearest_center].append(len(vertices))
        vertices.append(corner)


def add_new_vertices(vor, vertices, center, ridges, region_vertices, environment):
    # reconstruct a non-finite region
    # print("Add new vertices for center: ", center, vor.points[center])
    # print("Vor points: ", vor.points)
    # print("Vor vertices: ", vor.vertices)
    all_points_center = vor.points.mean(axis=0)
    new_region = [v for v in region_vertices if v >= 0]
    # line_lengtht = np.max(environment.bounds) - np.min(environment.bounds)
    line_lengtht = 10 * np.linalg.norm(
        np.ptp(np.vstack((vor.vertices, vor.points)), axis=0)
    )

    for neighbor, v1, v2 in ridges:
        # print("Ridge: ", v1, v2)
        # print("Center: ", center, vor.points[center])
        # print("Neighbor: ", neighbor, vor.points[neighbor])
        v1, v2 = sorted([v1, v2])
        ridges_to_check = []
        if v1 >= 0:
            contain1 = environment.contains(Point(vertices[v1]))
            contain2 = environment.contains(Point(vertices[v2]))
            # finite ridge: already in the region
            v1 = vor.vertices[v1]
            v2 = vor.vertices[v2]
            if contain1 and contain2:
                continue
            if not contain1 and not contain2:
                ridges_to_check.append((v1, v2))
                ridges_to_check.append((v2, v1))
            elif not contain1:
                ridges_to_check.append((v2, v1))
            else:
                ridges_to_check.append((v1, v2))
        elif v1 < 0:
            v2 = vor.vertices[v2]
            t = vor.points[neighbor] - vor.points[center]  # tangent
            t /= np.linalg.norm(t)
            n = np.array([-t[1], t[0]])  # normal

            midpoint = vor.points[[center, neighbor]].mean(axis=0)
            direction = np.sign(np.dot(midpoint - all_points_center, n)) * n
            far_point = (v2 + direction * line_lengtht).tolist()
            ridges_to_check.append((v2, far_point))
            if not environment.contains(Point(v2)):
                ridges_to_check.append((far_point, v2))

        new_vertices = []
        for v1, v2 in ridges_to_check:
            try:
                new_vertice = environment.intersection(LineString([v1, v2]))
                new_vertices.append(new_vertice.coords[1])
            except IndexError:
                # print("The vertice is outside the bounday, so not important")
                continue

        for new_vertice in new_vertices:
            new_region.append(len(vertices))
            vertices.append(new_vertice)
    return new_region


def limit_voronoi_to_environment(vor, environment: Polygon):
    if vor.points.shape[1] != 2:
        raise ValueError("Requires 2D input")

    new_regions = []
    vertices = vor.vertices.tolist()

    # Construct a map containing all ridges for a given point
    # all_ridges is dict that keeps the information of all the ridges for each point. Each ridge is indicated using a 3-tuple of (neighboring point, start_vertices_of_ridge, end_vertice_of_ridge)
    all_ridges = {}
    for (center, p2), (v1, v2) in zip(vor.ridge_points, vor.ridge_vertices):
        all_ridges.setdefault(center, []).append((p2, v1, v2))
        all_ridges.setdefault(p2, []).append((center, v1, v2))

    for center, region in enumerate(vor.point_region):
        region_vertices = vor.regions[region]

        # NOTE: Removed this, to help limit the regions which were not infinite, but one vertice was outside the environment.
        # # A simple finite region
        # if all(v >= 0 for v in region_vertices):
        #     new_regions.append(region_vertices)
        #     continue

        new_region = add_new_vertices(
            vor, vertices, center, all_ridges[center], region_vertices, environment
        )
        new_regions.append(new_region)

    add_corners(vor, vertices, new_regions, environment)

    new_regions, vertices = remove_vertices_outside_environment(
        vertices, new_regions, environment
    )
    for center, region in enumerate(new_regions):
        new_regions[center] = sort_region(vertices, region)
    return new_regions, np.asarray(vertices)


if __name__ == "__main__":
    # environment = Polygon([[0, 0], [0, 120], [220, 120], [220, 0]])
    environment = Polygon([[0, 0], [0, 8], [5, 8], [5, 0]])
    centers = np.array([[1, 5], [1, 3], [2, 7], [4, 6], [2, 5], [0.1, 1], [4.8, 3.2]])
    # centers = np.array([
    #     [0.1,   0.1],
    #     [104, 111],
    #     [109, 115]
    #     ])
    # centers = np.array(
    #     [
    #         [0.1, 0.1],
    #         [104, 111],
    #         [109, 115],
    #         [1, 5],
    #         [1, 3],
    #         [2, 7],
    #         [4, 6],
    #         [2, 5],
    #         [0.1, 1],
    #         [4.8, 3.2],
    #     ]
    # )
    # centers = np.array([
    #     [108.82026173,   2.00078604],
    #     [104.89368992, 111.204466  ],
    #     [109.33778995, 115.1136106 ]
    #     ])
    vor = Voronoi(centers)
    # print(vor.vertices)  # Verices of voronoi partitions
    # print(vor.regions)
    # print(
    #     vor.point_region
    # )  # Index of voronoi region for each point. Indexes start from 1, because 0 index is an empty region which I don't know why
    # print(
    #     vor.ridge_vertices
    # )  # Start and end of each ridge. Each ridge is between two vertices, and the number indicates between which two. -1 means oneside of ridge goes to infinity.
    # print(
    #     vor.ridge_points
    # )  # Indicates that ridge is located between which two centerois
    voronoi_plot_2d(vor)
    plt.show()

    regions, vertices = limit_voronoi_to_environment(vor, environment)

    visulizae_voronoi_partitions(vor, regions, vertices)
