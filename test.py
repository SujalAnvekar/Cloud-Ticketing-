import uuid
import jwt

from connection.security import create_access_token, SECRET_KEY, ALGORITHM

# Generate a sample UUID
user_id = uuid.uuid4()

# Generate JWT
token = create_access_token(user_id, "user")

print("Generated Token:")
print(token)

# Decode JWT to verify its contents
payload = jwt.decode(
    token,
    SECRET_KEY,
    algorithms=[ALGORITHM]
)

print("\nDecoded Payload:")
print(payload)

print("\nOriginal UUID:", user_id)
print("Recovered UUID:", uuid.UUID(payload["sub"]))

print("\nJWT test successful!")