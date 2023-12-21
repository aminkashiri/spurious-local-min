import numpy as np
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
import random

random.seed(1)

X = np.array([[0, 0], [0, 1000], [20000, 0], [20000, 1000]])
print(X)

# plt.scatter(X[:, 0], X[:, 1])
# plt.axis("equal")
# plt.show()

# x_range = [-1000, 21000]
# y_range = [-1000, 2000]

# number_of_charts = 20
# samples_per_chart = 10000

x_range = [-5000, 25000]
y_range = [-4000, 5000]

number_of_charts = 20
samples_per_chart = 40000


for i in range(number_of_charts):
    print("Chart ", i)
    cluster_1_start_x = random.random() * (x_range[1] - x_range[0]) + x_range[0]
    cluster_1_start_y = random.random() * (y_range[1] - y_range[0]) + y_range[0]
    good_configuration = []
    bad_configuration = []

    for j in range(samples_per_chart):
        cluster_2_start_x = random.random() * (x_range[1] - x_range[0]) + x_range[0]
        cluster_2_start_y = random.random() * (y_range[1] - y_range[0]) + y_range[0]

        kmeans = KMeans(
            n_clusters=2,
            random_state=0,
            n_init=1,
            init=[
                [cluster_1_start_x, cluster_1_start_y],
                [cluster_2_start_x, cluster_2_start_y],
            ],
        ).fit(X)

        if (kmeans.labels_ == np.array([0, 1, 0, 1])).all() or (
            kmeans.labels_ == np.array([1, 0, 1, 0])
        ).all():
            bad_configuration.append([cluster_2_start_x, cluster_2_start_y])
        elif (kmeans.labels_ == np.array([1, 1, 0, 0])).all() or (
            kmeans.labels_ == np.array([0, 0, 1, 1])
        ).all():
            good_configuration.append([cluster_2_start_x, cluster_2_start_y])
        else:
            print(kmeans.labels_)
            print("NONE")
            clusters1 = X[kmeans.labels_ == 1]
            clusters2 = X[kmeans.labels_ == 0]

            plt.scatter(clusters1[:, 0], clusters1[:, 1])
            plt.scatter(clusters2[:, 0], clusters2[:, 1], c="red")
            plt.axis("equal")
            plt.show()
        
    good_configuration = np.array(good_configuration)
    bad_configuration = np.array(bad_configuration)
    plt.scatter(good_configuration[:,0], good_configuration[:,1], c="blue", s=0.7)
    plt.scatter(bad_configuration[:,0], bad_configuration[:,1], c = "red", s=0.7)
    plt.scatter(X[:,0], X[:,1], c = "black")
    plt.scatter([cluster_1_start_x], [cluster_1_start_y], c = "yellow")
    plt.axis("equal")
    plt.xlabel("X")
    plt.xlabel("Y")
    plt.legend(["Good start for c2", "Bad start for c2", "Points of interest", "c1 starting point"])
    plt.savefig(f"./results/rectangular_density_2/case3/result_{i}")
    plt.clf()
    # plt.show()
