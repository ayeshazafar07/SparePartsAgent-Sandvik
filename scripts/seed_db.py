# scripts/seed_db.py
from src.database import init_db, add_group, add_user_to_group, add_user
from src.auth import hash_password

# Step 0: Recreate DB
init_db()

# Step 1: Create groups
groups = ["Finnish Service Team", "Swedish Service Team"]
for g in groups:
    add_group(g)

# Step 2: Add normal users
fi_users = [
    ("liisa.hartikainen","Liisa Hartikainen"),
    ("mikko.salonen","Mikko Salonen"),
    ("jani.lehtinen","Jani Lehtinen"),
    ("amelia.korhonen","Amelia Korhonen"),
]
se_users = [
    ("erik.nilsson","Erik Nilsson"),
    ("sofia.larsson","Sofia Larsson"),
    ("henrik.bjork","Henrik Bjork"),
    ("marcus.sundberg","Marcus Sundberg"),
]

for u, full in fi_users:
    user_id = add_user(u, hash_password("password"), full, "user")
    add_user_to_group(u, "Finnish Service Team")

for u, full in se_users:
    user_id = add_user(u, hash_password("password"), full, "user")
    add_user_to_group(u, "Swedish Service Team")

# Step 3: Add Mikko superuser
add_user("mikko.tammi", hash_password("password"), "Mikko Tammi", "super")
for g in groups:
    add_user_to_group("mikko.tammi", g)

print("Seeding complete.")
