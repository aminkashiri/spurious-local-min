import numpy as np
from scipy.integrate import dblquad


def tripoly(poly):
    return np.array([(poly[0], b, c) for b, c in zip(poly[1:], poly[2:])])


def get_lower_bound(a, b, c, second=False):
    def lower_bound_case1(x):
        y = (c[1] - a[1]) / (c[0] - a[0]) * (x - a[0]) + a[1]
        return y

    def lower_bound_case2(x):
        y = (b[1] - a[1]) / (b[0] - a[0]) * (x - a[0]) + a[1]
        return y

    def lower_bound_case2_second(x):
        y = (c[1] - b[1]) / (c[0] - b[0]) * (x - b[0]) + b[1]
        return y

    if b[1] >= (c[1] - a[1]) / (c[0] - a[0]) * (b[0] - a[0]) + a[1]:
        return lower_bound_case1
    else:
        if second:
            return lower_bound_case2_second
        else:
            return lower_bound_case2


def get_upper_bound(a, b, c, second=False):
    # Case 1 is when b is higher than ac line
    def upper_bound_case1(x):
        y = (b[1] - a[1]) / (b[0] - a[0]) * (x - a[0]) + a[1]
        return y

    def upper_bound_case1_second(x):
        y = (c[1] - b[1]) / (c[0] - b[0]) * (x - b[0]) + b[1]
        return y

    def upper_bound_case2(x):
        y = (c[1] - a[1]) / (c[0] - a[0]) * (x - a[0]) + a[1]
        return y

    if b[1] >= (c[1] - a[1]) / (c[0] - a[0]) * (b[0] - a[0]) + a[1]:
        if second:
            return upper_bound_case1_second
        else:
            return upper_bound_case1
    else:
        return upper_bound_case2


def integrate_over_triangle(func, triangle):

    if type(triangle) == np.ndarray:
        triangle = triangle.tolist()
    a, b, c = sorted(triangle)
    integral = 0
    if b[0] > a[0]:
        integral += dblquad(
            func, a[0], b[0], get_lower_bound(a, b, c), get_upper_bound(a, b, c)
        )[0]
    if c[0] > b[0]:
        integral += dblquad(
            func,
            b[0],
            c[0],
            get_lower_bound(a, b, c, True),
            get_upper_bound(a, b, c, True),
        )[0]
    return integral


def integrate_over_polygon(func, polygon):
    integral = 0
    triangles = tripoly(polygon)
    for triangle in triangles:
        integral += integrate_over_triangle(func, triangle)
    return integral


if __name__ == "__main__":
    func = lambda x, y: x**2 + y**2
    polygon = [[0, 0], [0, 8], [5, 8], [5, 0]]
    print(integrate_over_polygon(func, polygon))
