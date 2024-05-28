import numpy as np
from math import pi, exp
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from scipy.integrate import dblquad


def np_gaussian(x, y):
    out = 1 / ((2 * pi)) * np.exp((-1 / 2) * (x**2 + y**2))
    return out


def gaussian(x, y):
    out = 1 / ((2 * pi)) * exp((-1 / 2) * (x**2 + y**2))
    return out


# print(X.shape, Y.shape, Z.shape)

line = lambda x: 3 * x + 1
com_x = dblquad(lambda y, x: gaussian(x, y) * x, -np.inf, np.inf, line, np.inf)[0]
com_y = dblquad(lambda y, x: gaussian(x, y) * y, -np.inf, np.inf, line, np.inf)[0]


N = 100
X = np.linspace(-5, 5, N)
Y = np.linspace(-5, 5, N)
grid_X, grid_Y = np.meshgrid(X, Y)

Z = np_gaussian(grid_X, grid_Y)

line_Y = line(X)

plt.contourf(X, Y, Z)
plt.scatter([com_x], [com_y], c="red")
# plt.scatter([com_x], [com_y], c="red")
plt.plot(X, line_Y, c="blue")
plt.axis("equal")
plt.show()

# exit()


np.random.seed(1)

a = 30
b = 10

cluster_centers = np.array(
    [
        [0, 0],
        [0, b],
        [a, 0],
        [a, b],
    ]
)


grid_X = []
for i in range(4):
    grid_X.append(
        np.random.multivariate_normal(cluster_centers[i], np.eye(2, 2) * 3, 1000)
    )

# X1 = X1 + np.array([0,100])
# X2 = X2 + np.array([0,-100])
# X3 = X3 + np.array([400,0])
print(grid_X[0].shape)

grid_X = np.concatenate(grid_X, axis=0)

# X = np.zeros((0,2))
# # for i in range(3):
# X = np.concatenate((X, X1), axis=0)
# X = np.concatenate((X, X2), axis=0)
# X = np.concatenate((X, X3), axis=0)


print(grid_X.shape)
# plt.scatter(X[:,1], X[:, 0])
# plt.show()


# kmeans = KMeans(n_clusters=4, random_state=0, n_init=1, init=[[1,1], [10,0.01], [10,-0.01]]).fit(X)
kmeans = KMeans(n_clusters=4, random_state=0, n_init=1).fit(grid_X)

# print(kmeans.labels_)
print(kmeans.cluster_centers_)
print(kmeans.inertia_)

colors = ["red", "blue", "green", "yellow"]
clusters = []
for i in range(4):
    clusters.append(grid_X[kmeans.labels_ == i])

for i in range(4):
    plt.scatter(clusters[i][:, 0], clusters[i][:, 1], c=colors[i])
plt.axis("equal")
plt.show()
