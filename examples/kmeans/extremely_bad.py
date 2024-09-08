import numpy as np
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from scipy.stats import multivariate_normal

np.random.seed(1)

a = 100
sigma = 5

min_x, max_x = 0, 2 * a + 2 * sigma
min_y, max_y = 0, 2 * a + 2 * sigma

covariance = np.eye(2) * sigma
pdf1 = multivariate_normal(mean=[sigma, a], cov=covariance).pdf
pdf2 = multivariate_normal(mean=[sigma, -1 * a], cov=covariance).pdf
pdf3 = multivariate_normal(mean=[2 * a + sigma, 0], cov=covariance).pdf

def normalize_density_function():
    def density_func_init(y, x):
        if y < max_y and y > min_y and x < max_x and x > min_x:
            X = np.dstack((x, y))
            return 1 / 3 * pdf1(X) + 1 / 3 * pdf2(X) + 1 / 3 * pdf3(X)
        return 0
    


environment = Polygon([[min_x, min_y], [min_x, max_y], [max_x, max_y], [max_x, min_y]])

num_clusters = 18

centroids = lloyds_method_continuous(
    density_func, num_clusters, environment, max_iterations=10
)

print("Final Centroids:")
print(centroids)

cluster_centers = np.array([[0, -5], [0, 5], [10, 0]])

X1 = np.random.multivariate_normal(cluster_centers[0], np.eye(2, 2), 100)
X2 = np.random.multivariate_normal(cluster_centers[1], np.eye(2, 2), 100)
X3 = np.random.multivariate_normal(cluster_centers[2], np.eye(2, 2), 100)

X1 = X1 + np.array([0, 100])
X2 = X2 + np.array([0, -100])
X3 = X3 + np.array([400, 0])


X = np.zeros((0, 2))
# for i in range(3):
X = np.concatenate((X, X1), axis=0)
X = np.concatenate((X, X2), axis=0)
X = np.concatenate((X, X3), axis=0)

print(X.shape)
# plt.scatter(X[:,1], X[:, 0])
# plt.show()

# Bad 1
kmeans = KMeans(
    n_clusters=3, random_state=0, n_init=1, init=[[1, 1], [10, 0.01], [10, -0.01]]
).fit(X)
# Bad 2
kmeans = KMeans(
    n_clusters=3, random_state=0, n_init=1, init=[[1, 1], [210, 1], [205, 2]]
).fit(X)
# kmeans = KMeans(n_clusters=3, random_state=0, n_init=1, init=[[1,1], [2100,1], [2005,2]]).fit(X)

# Good 1
# kmeans = KMeans(n_clusters=3, random_state=0, n_init=1, init=[[0.3, -1], [0.5, 4], [10,-0.01]]).fit(X)
# Good 2
# kmeans = KMeans(n_clusters=3, random_state=0, n_init=1, init=[[1,1009], [-5,-500], [2005,2]]).fit(X)

# print(kmeans.labels_)
print(kmeans.cluster_centers_)
print(kmeans.inertia_)

clusters1 = X[kmeans.labels_ == 0]
clusters2 = X[kmeans.labels_ == 1]
clusters3 = X[kmeans.labels_ == 2]

plt.scatter(clusters1[:, 0], clusters1[:, 1], c="green")
plt.scatter(clusters2[:, 0], clusters2[:, 1], c="red")
plt.scatter(clusters3[:, 0], clusters3[:, 1], c="blue")
plt.axis("equal")
plt.show()
