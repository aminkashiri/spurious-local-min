import numpy as np
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt

# # X = np.array([[1, 2], [1, 4], [1, 0],
# #               [10, 2], [10, 4], [10, 0]])
# X = np.ones((1000,2000))
# X[10:990, 10:1990] = 0
# X = np.where(X == 1)
# X = np.vstack((X[0], X[1])).T
# # print(X)
# print(X.shape)
# plt.plot([400], [500], marker="x", markersize=10, c="red")
# plt.plot([1600], [500], marker="x", markersize=10, c="red")
# X1 = X[X[:,1]>1000] 
# X2 = X[X[:,1]<1000] 
# plt.scatter(X1[:,1], X1[:, 0], s=1, c="blue")
# plt.scatter(X2[:,1], X2[:, 0], s=1, c="green")
# plt.axis("equal")
# plt.show()
# exit()

a = 2000
b = 1000

X = np.array([[0, 0], [0, b], [a, 0], [a, b]])

# plt.scatter(X[:,0], X[:,1], c="blue")
# plt.axis("equal")
# plt.show()

# plt.scatter(X[:3,0], X[:3,1], c="blue")
# plt.scatter(X[3:,0], X[3:,1], c="green")
# plt.scatter([500,2000],[400,1000], marker="x", c="red")
# plt.scatter(X[:,0], X[:,1], c="blue")
# plt.axis("equal")
# plt.show()


# plt.scatter(X[:2,0], X[:2,1], c="blue")
# plt.scatter(X[2:,0], X[2:,1], c="green")
# plt.scatter([0,2000],[500,500], marker="x", c="red")
# plt.axis("equal")
# plt.show()

plt.scatter(X[0,0], X[0,1], c="blue")
plt.scatter(X[2,0], X[2,1], c="blue")
plt.scatter(X[1,0], X[1,1], c="green")
plt.scatter(X[3,0], X[3,1], c="green")
plt.scatter([1000,1000], [0,1000], marker="x", c="red")
plt.axis("equal")
plt.show()