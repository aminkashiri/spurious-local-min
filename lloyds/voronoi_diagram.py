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


def sort_region(all_vertices, region):
    # sort region counterclockwise
    vs = np.asarray([all_vertices[v] for v in region])
    c = vs.mean(axis=0)
    angles = np.arctan2(vs[:, 1] - c[1], vs[:, 0] - c[0])
    region = np.array(region)[np.argsort(angles)]
    return region


def remove_vertices_outside_domain(vertices, new_regions, domain):
    mapping = {}
    index = 0
    to_remove = []
    for i, vertice in enumerate(vertices):
        if domain.buffer(1e-5).contains(Point(vertice)):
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


def add_corners(vor, vertices, new_regions, domain):
    X, Y = domain.exterior.coords.xy
    corners = list(zip(X, Y))[:-1]

    for corner in corners:
        nearest_center = np.argmin(np.sum((vor.points - corner) ** 2, axis=1))
        new_regions[nearest_center].append(len(vertices))
        vertices.append(corner)


def add_new_vertices(vor, vertices, center, ridges, region_vertices, domain):
    all_points_center = vor.points.mean(axis=0)
    new_region = [v for v in region_vertices if v >= 0]
    line_lengtht = 10 * np.linalg.norm(
        np.ptp(np.vstack((vor.vertices, vor.points)), axis=0)
    )

    for neighbor, v1, v2 in ridges:
        v1, v2 = sorted([v1, v2])
        ridges_to_check = []
        if v1 >= 0:
            contain1 = domain.contains(Point(vertices[v1]))
            contain2 = domain.contains(Point(vertices[v2]))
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
            t = vor.points[neighbor] - vor.points[center]
            t /= np.linalg.norm(t)
            n = np.array([-t[1], t[0]])

            midpoint = vor.points[[center, neighbor]].mean(axis=0)
            direction = np.sign(np.dot(midpoint - all_points_center, n)) * n
            far_point = (v2 + direction * line_lengtht).tolist()
            ridges_to_check.append((v2, far_point))
            if not domain.contains(Point(v2)):
                ridges_to_check.append((far_point, v2))

        new_vertices = []
        for v1, v2 in ridges_to_check:
            try:
                new_vertice = domain.intersection(LineString([v1, v2]))
                new_vertices.append(new_vertice.coords[1])
            except IndexError:
                continue

        for new_vertice in new_vertices:
            new_region.append(len(vertices))
            vertices.append(new_vertice)
    return new_region


def limit_voronoi_to_domain(vor, domain):
    if vor.points.shape[1] != 2:
        raise ValueError("Requires 2D input")

    new_regions = []
    vertices = vor.vertices.tolist()

    # Maps each point to its incident ridges as (neighbor, ridge_v1, ridge_v2) tuples.
    all_ridges = {}
    for (center, p2), (v1, v2) in zip(vor.ridge_points, vor.ridge_vertices):
        all_ridges.setdefault(center, []).append((p2, v1, v2))
        all_ridges.setdefault(p2, []).append((center, v1, v2))

    for center, region in enumerate(vor.point_region):
        region_vertices = vor.regions[region]

        # Reconstruct every region (not just infinite ones) so that finite
        # regions with vertices outside the domain are also clipped correctly.
        new_region = add_new_vertices(
            vor, vertices, center, all_ridges[center], region_vertices, domain
        )
        new_regions.append(new_region)

    add_corners(vor, vertices, new_regions, domain)

    new_regions, vertices = remove_vertices_outside_domain(
        vertices, new_regions, domain
    )
    for center, region in enumerate(new_regions):
        new_regions[center] = sort_region(vertices, region)
    return new_regions, np.asarray(vertices)


if __name__ == "__main__":
    domain = Polygon([[0, 0], [0, 8], [5, 8], [5, 0]])
    centers = np.array([[1, 5], [1, 3], [2, 7], [4, 6], [2, 5], [0.1, 1], [4.8, 3.2]])
    vor = Voronoi(centers)
    voronoi_plot_2d(vor)
    plt.show()

    regions, vertices = limit_voronoi_to_domain(vor, domain)

    visulizae_voronoi_partitions(vor, regions, vertices)
