from phe import paillier
import json

# 1) keys
public_key, private_key = paillier.generate_paillier_keypair(n_length=1024)

# 2) encrypt / decrypt (works for ints and floats, positive and negative)
a = public_key.encrypt(3.5)
b = public_key.encrypt(-1.25)
print(private_key.decrypt(a))           # 3.5

# 3) what you CAN do on ciphertexts
print(private_key.decrypt(a + b))       # ciphertext + ciphertext -> 2.25
print(private_key.decrypt(a + 10))      # ciphertext + plain number -> 13.5
print(private_key.decrypt(a - b))       # subtraction -> 4.75
print(private_key.decrypt(a * 2))       # ciphertext * plain number -> 7.0
print(private_key.decrypt(a / 2))       # division by a plain number -> 1.75
print(private_key.decrypt(-a))          # negation -> -3.5

# sum of a list of ciphertexts
values = [1.5, 2.5, 3.0]
enc_values = [public_key.encrypt(v) for v in values]
print(private_key.decrypt(sum(enc_values)))   # 7.0

# 4) what you CANNOT do: ciphertext * ciphertext
try:
    a * b
except TypeError as e:
    print("not allowed:", e)

# 5) encryption is randomized: same number, different ciphertexts
c1 = public_key.encrypt(5)
c2 = public_key.encrypt(5)
print(c1.ciphertext() == c2.ciphertext())     # False
print(private_key.decrypt(c1) == private_key.decrypt(c2))  # True

# 6) sending keys and ciphertexts as JSON (sensor -> controller -> actuator)
msg = json.dumps({
    "n": public_key.n,
    "ciphertext": str(a.ciphertext()),
    "exponent": a.exponent,
})

data = json.loads(msg)
pk2 = paillier.PaillierPublicKey(n=data["n"])
a2 = paillier.EncryptedNumber(pk2, int(data["ciphertext"]), data["exponent"])
print(private_key.decrypt(a2))                # 3.5

# 7) precision / exponent: floats are stored as integer * 2^exponent
print(a.exponent)
