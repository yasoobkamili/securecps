import numpy as np
import matplotlib.pyplot as plt
from phe import paillier
from pathlib import Path

# system: x[k+1] = a*x[k] + b*u[k]
a = 1.2    # unstable on its own (a > 1)
b = 1.0
K = 0.7    # feedback gain, u = -K*x
steps = 20
x0 = 1.0

print("closed-loop pole:", a - b * K)   # 0.5, inside the unit circle -> stable

public_key, private_key = paillier.generate_paillier_keypair(n_length=1024)

# 1) plain simulation
x = x0
plain = [x]
for k in range(steps):
    u = -K * x
    x = a * x + b * u
    plain.append(x)

# 2) encrypted simulation: the controller only sees encrypted x
x = x0
encrypted = [x]
for k in range(steps):
    enc_x = public_key.encrypt(x)       # sensor
    enc_u = enc_x * (-K)                # controller: ciphertext * plaintext gain
    u = private_key.decrypt(enc_u)      # actuator
    x = a * x + b * u
    encrypted.append(x)

print("max difference:", max(abs(p - e) for p, e in zip(plain, encrypted)))

plt.plot(plain, "o-", label="plain")
plt.plot(encrypted, "x--", label="encrypted")
plt.xlabel("step k")
plt.ylabel("x[k]")
plt.legend()
# plt.savefig("results/scalar_comparison.png", dpi=150)
out_dir = Path(__file__).resolve().parent.parent / "results"
out_dir.mkdir(exist_ok=True)
plt.savefig(out_dir / "scalar_comparison.png", dpi=150)
plt.show()