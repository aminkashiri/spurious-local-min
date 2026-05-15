# Multi-Robot Coverage Control with Bounded Suboptimality Guarantees

A research project on the **multi-robot coverage control problem**: given a team of robots and an environment with a known importance density, drive the robots to a configuration that minimizes the coverage cost. The standard gradient-based controller (Lloyd's algorithm) is known to be locally stable, but this work shows it can converge to configurations that are **arbitrarily worse than the global optimum**, and introduces a new controller with a **provable 25-approximation guarantee**.

📄 Paper: [IEEE Control Systems Letters, 2024](https://ieeexplore.ieee.org/abstract/document/10909188) · [PDF](Optimality_Stability_of_Centroidal_Voronoi_Tessellations.pdf) — Kashiri & Yazıcıoğlu, Northeastern University


<!-- ![Demo](output.gif) -->
<p align="center">
  <img src="output.gif" alt="Demo" />
</p>


The project has **three components**:

- **Theoretical analysis**
  - Construction of an environment in which Lloyd's algorithm converges to an arbitrarily bad equilibrium.
  - Stability proof of the bad equilibrium via a Lyapunov argument.
  - Adaptation of the multi-swap heuristic to a continuous, non-subadditive coverage cost, with a constant-factor approximation bound.


- **Simulation**
  - Continuous-domain Lloyd's algorithm in [`lloyds/`](lloyds/).
  - Polygon integration of arbitrary density functions.
  - Stack: **Python, NumPy, SciPy, Shapely, Matplotlib**.


- **Hardware experiments**
  - Three **Moorebot Scout** robots running **ROS** on ARM, coordinated by a central server over **TCP sockets**.
  - **Multithreaded** server coordinating concurrent swap proposals from independent robot clients.
  - **OpenCV** vision pipeline: chessboard intrinsic calibration + **ArUco**-marker pose estimation + PnP world-frame transform, running at 60 fps on a 1920×1200 overhead camera.


| Lloyd's algorithm equilibrium | Configuration found by the proposed controller |
|:---:|:---:|
| ![bad](openshot_assets/extremely_bad_white.png) | ![optimal](openshot_assets/optimal_white.png) |


---

## Quick Start

### Install
```bash
pip install -r requirements.txt
```

### Simulation (no hardware required)

```bash
# Lloyd's algorithm — converges to a bad local minimum
python lloyds/Lloyds_control.py

# Proposed multi-swap controller — escapes the bad minimum
python one_swap/centralized.py
```


### Hardware experiment (three Moorebot Scouts + overhead camera)

```bash
# 1. Calibrate the overhead camera (chessboard intrinsics)
python calibration/calibration.py

# 2. Deploy the robot-side client to each Moorebot
bash one_swap/copy_to_robot.sh

# 3a. Start the server (single-threaded swap search)
python one_swap/server.py

# 3b. ...or the multithreaded server (parallel swap search via process pool)
python one_swap/server_multithreaded.py
```


#### Repository layout:

| Path | Description |
|------|-------------|
| [`lloyds/`](lloyds/) | Continuous-domain Lloyd's algorithm, polygon integration over Voronoi Cell |
| [`one_swap/centralized.py`](one_swap/centralized.py) | Simulation of the proposed multi-swap controller |
| [`one_swap/server.py`](one_swap/server.py), [`server_multithreaded.py`](one_swap/server_multithreaded.py) | Central server for hardware experiments (camera + robot coordination) |
| [`one_swap/client.py`](one_swap/client.py) | Robot-side client, deployed on each Moorebot |
| [`calibration/`](calibration/) | OpenCV camera intrinsic calibration from chessboard images |
| [`localization/`](localization/) | ArUco-marker detection and world-frame pose estimation |
| [`examples/`](examples/) | Density functions and test environments, including the adversarial case from the paper |


# Citation

```bibtex
@ARTICLE{10909188,
  author={Kashiri, Amin and Yazıcıoğlu, Yasin},
  journal={IEEE Control Systems Letters},
  title={Multi-Robot Coverage Control With Bounded Suboptimality Guarantees},
  year={2024},
  volume={8},
  pages={3476-3481},
  doi={10.1109/LCSYS.2025.3547687}
}
```


# Contact

Amin Kashiri — Northeastern ECE — kashiri.a@northeastern.edu
