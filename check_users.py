from app import db, User

users = User.query.all()
for user in users:
    print(f'ID: {user.id}, Username: {user.username}, Role: {user.role}, Lead ID: {user.lead_id}')