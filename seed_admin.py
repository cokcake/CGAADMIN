from werkzeug.security import generate_password_hash
from database import get_db_connection

username = "admin"
password = "1234"  # เปลี่ยนได้

conn = get_db_connection()
cur = conn.cursor()
cur.execute(
    """
    INSERT INTO admin_users (username, password_hash, is_active)
    VALUES (%s, %s, 1)
    ON DUPLICATE KEY UPDATE
        password_hash = VALUES(password_hash),
        is_active = 1
    """,
    (username, generate_password_hash(password)),
)
cur.close()
conn.close()

print("Seeded admin user:", username)
