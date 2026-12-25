import numpy as np
import matplotlib.pyplot as plt
from scipy.linalg import expm
from phe import paillier
from pathlib import Path

# ---- Example 5.2: double integrator, q'' = u, y = q, x = (q, q') ----
A = np.array([[0.0, 1.0], [0.0, 0.0]])
B = np.array([[0.0], [1.0]])
C = np.array([[1.0, 0.0]])

# Part 1: check the closed form e^{At} = [[1, t], [0, 1]] from the book
t = 1.7
print("expm(A*t):\n", expm(A * t))
print("book formula:\n", np.array([[1.0, t], [0.0, 1.0]]))

# homogeneous solution (u = 0): x1(t) = x1(0) + t*x2(0), x2(t) = x2(0)
x0 = np.array([1.0, 0.5])
print("x(t) numeric:", expm(A * t) @ x0)
print("x(t) book   :", [x0[0] + t * x0[1], x0[1]])

# ---- Part 2: state feedback u = -K x + kr*r (Chapter 6) ----
# closed-loop polynomial: s^2 + k2*s + k1  ->  k1 = w0^2, k2 = 2*zeta*w0
zeta, w0 = 0.7, 2.0
K = np.array([[w0**2, 2 * zeta * w0]])       # [4, 2.8]
kr = K[0, 0]                                 # = -1 / (C (A-BK)^-1 B) = k1
r = 1.0
print("K =", K, " kr =", kr)
print("closed-loop poles:", np.linalg.eigvals(A - B @ K))

# exact discretization: Ad = e^{A dt}, Bd = integral of e^{As} B ds
dt = 0.02
Ad = np.array([[1.0, dt], [0.0, 1.0]])
Bd = np.array([[dt**2 / 2], [dt]])
steps = 400   # 8 seconds


def simulate(encrypted):
    if encrypted:
        pub, priv = paillier.generate_paillier_keypair(n_length=1024)
    x = np.zeros(2)
    xs, us = [x.copy()], []
    for _ in range(steps):
        if not encrypted:
            u = -K[0, 0] * x[0] - K[0, 1] * x[1] + kr * r
        else:
            enc_x = [pub.encrypt(float(v)) for v in x]                  # sensor
            enc_u = enc_x[0] * float(-K[0, 0]) + enc_x[1] * float(-K[0, 1]) + kr * r  # controller
            u = priv.decrypt(enc_u)                                     # actuator
        x = Ad @ x + Bd.flatten() * u
        xs.append(x.copy())
        us.append(u)
    return np.array(xs), np.array(us)


x_plain, u_plain = simulate(False)
x_enc, u_enc = simulate(True)
print("max |x_plain - x_enc|:", np.abs(x_plain - x_enc).max())

tt = np.arange(steps + 1) * dt
plt.plot(tt, x_plain[:, 0], label="plain")
plt.plot(tt, x_enc[:, 0], "--", label="encrypted")
plt.axhline(r, color="gray", lw=0.5)
plt.xlabel("t [s]")
plt.ylabel("position q")
plt.legend()
# plt.savefig("/results/double_integrator_comparison.png", dpi=150)
out_dir = Path(__file__).resolve().parent.parent / "results"
out_dir.mkdir(exist_ok=True)
plt.savefig(out_dir / "double_integrator_comparison.png", dpi=150)
plt.show()