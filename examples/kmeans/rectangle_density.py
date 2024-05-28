import numpy as np
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt

# X = np.array([[1, 2], [1, 4], [1, 0],
#               [10, 2], [10, 4], [10, 0]])
X = np.ones((1000,2000))
X[10:990, 10:1990] = 0
X = np.where(X == 1)
X = np.vstack((X[0], X[1])).T
# print(X)
print(X.shape)
# plt.plot([1000], [0], marker="x", markersize=20, markeredgecolor="red", markerfacecolor="green")
# plt.plot([1000], [1000], marker="x", markersize=20, markeredgecolor="red", markerfacecolor="cyan")
X1 = X[X[:,0]>500] 
X2 = X[X[:,0]<500] 
plt.scatter(X1[:,1], X1[:, 0], s=1)
plt.scatter(X2[:,1], X2[:, 0], s=1)
plt.axis("equal")
plt.show()
exit()

# kmeans = KMeans(n_clusters=2, random_state=0, n_init=1, init=[[1000,5], [1000,995]]).fit(X)
kmeans = KMeans(n_clusters=2, random_state=0, n_init=1, init=[[500,300], [1500,600]]).fit(X)
print(kmeans.labels_)
print(kmeans.cluster_centers_)

# n = 10
# xy_min = [0, 0]
# xy_max = [10, 20]
# data = np.random.uniform(low=xy_min, high=xy_max, size=(n,2))

clusters1 = X[kmeans.labels_==1]
clusters2 = X[kmeans.labels_==0]


plt.plot([kmeans.cluster_centers_[0][1]], [kmeans.cluster_centers_[0][0]], marker="x", markersize=20, markeredgecolor="red", markerfacecolor="green")
plt.plot([kmeans.cluster_centers_[1][1]], [kmeans.cluster_centers_[1][0]], marker="x", markersize=20, markeredgecolor="red", markerfacecolor="cyan")


plt.scatter(clusters1[:,1], clusters1[:, 0])
plt.scatter(clusters2[:,1], clusters2[:, 0], c="red")
plt.axis("equal")
plt.show()