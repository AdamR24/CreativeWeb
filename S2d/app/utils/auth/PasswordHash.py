import argon2

class PasswordHasher:
    def __init__(self):
        self.hasher = argon2.PasswordHasher(time_cost=2, memory_cost=19456, parallelism=1) # OWASP standard

    def verify_password(self, password, pwhash):
        try:
            return self.hasher.verify(pwhash, password)
        except (argon2.exceptions.VerifyMismatchError, argon2.exceptions.VerificationError, argon2.exceptions.InvalidHashError):
            return False

    def hash_password(self, password):
        return self.hasher.hash(password)