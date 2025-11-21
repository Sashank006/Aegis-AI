from passlib.context import CryptContext

# Use the same hashing settings as your application
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

password_to_hash = "worker"
hashed_password = pwd_context.hash(password_to_hash)

print(f"The password is: {password_to_hash}")
print(f"The hashed version is: {hashed_password}")