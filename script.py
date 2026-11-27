from connection.database import SessionLocal
from connection.security import hash_password
from models.table import Login

# Old user and admin usernames
old_usernames = ["sujal123"]

db = SessionLocal()

try:
    users = db.query(Login).filter(
        Login.username.in_(old_usernames)
    ).all()

    for user in users:
        user.password = hash_password(user.password)
        print(f"Password hashed: {user.username} ({user.type})")

    db.commit()
    print("Both passwords updated successfully!")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()