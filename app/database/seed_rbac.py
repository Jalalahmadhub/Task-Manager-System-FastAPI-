from sqlalchemy.orm import Session
from app.database.db import SessionLocal
from app.models.role import Role
from app.models.permission import Permission
from app.models.role_permission import RolePermission
from app.models.user import User
from app.models.user_role import UserRole
from app.utils.auth_utils import hash_password

def seed_rbac(create_default_admin: bool = True):
    db: Session = SessionLocal()

    try:
        # If roles exist, assume already seeded
        if db.query(Role).count() > 0:
            return

        # Create Roles
        admin_role = Role(name="admin")
        user_role = Role(name="user")
        db.add_all([admin_role, user_role])
        db.commit()
        db.refresh(admin_role)
        db.refresh(user_role)

        # Create Permissions
        permissions = [
            "create_user",
            "delete_user",
            "view_users",
            "create_task",
            "admin_create_task",
            "update_task",
            "delete_task",
            "view_all_tasks",
            "update_own_task",
            "delete_own_task",
            "view_own_tasks",
        ]
        perm_objects = [Permission(name=p) for p in permissions]
        db.add_all(perm_objects)
        db.commit()


        # Assign Permissions to Roles
        all_perms = db.query(Permission).all()
        # Admin gets all permissions
        for perm in all_perms:
            db.add(RolePermission(role_id=admin_role.id, permission_id=perm.id))
        # User gets limited permissions
        user_perm_names = [
            "create_task",
            "update_own_task",
            "delete_own_task",
            "view_own_tasks",
        ]
        for pname in user_perm_names:
            p = db.query(Permission).filter_by(name=pname).first()
            if p:
                db.add(RolePermission(role_id=user_role.id, permission_id=p.id))
        db.commit()

        # Create Default Admin User
        if create_default_admin:
            default_admin_email = "admin@example.com"
            if db.query(User).filter_by(email=default_admin_email).count() == 0:
                admin_user = User(
                    username="admin",
                    email=default_admin_email,
                    password=hash_password("admin123")
                )
                db.add(admin_user)
                db.commit()
                db.refresh(admin_user)

                # Assign admin role via UserRole
                db.add(UserRole(user_id=admin_user.id, role_id=admin_role.id))
                db.commit()

    finally:
        db.close()

# Run seed 
if __name__ == "__main__":
    seed_rbac()
