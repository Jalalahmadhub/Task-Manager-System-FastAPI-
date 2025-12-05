from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.database.db import get_db
from app.models.user import User
from app.models.user_role import UserRole
from app.models.permission import Permission
import os
from dotenv import load_dotenv
from passlib.context import CryptContext
from sqlalchemy.orm import joinedload


load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# Password Hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

# JWT Token Creation
def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# Get Current User
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("id")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    # Load user and roles
    user = db.query(User)\
        .options(joinedload(User.roles).joinedload(UserRole.role))\
        .filter(User.id == user_id)\
        .first()
    
    if user is None:
        raise credentials_exception

    return user

# Admin Only Access
def require_admin(current_user: User = Depends(get_current_user)):
    user_role_names = [ur.role.name for ur in current_user.roles]
    if "admin" not in user_role_names:
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    return current_user


def get_user_permissions(user: User):
    permissions = []
    for ur in user.roles:       # iterate UserRole objects
        role = ur.role          # Role object
        permissions.extend([p.name for p in role.permissions])
    return permissions

# Permission Checker
def require_permission(permission_name: str):
    """
    Dependency to check if current user has a specific permission.
    Usage:
        current_user: User = Depends(require_permission("create_task"))
    """
    def permission_checker(current_user: User = Depends(get_current_user)):
        # Collect all permissions from all roles
        role_permissions = []
        for ur in current_user.roles:           # iterate UserRole objects
            role = ur.role                      # Role object
            role_permissions.extend([p.name for p in role.permissions])
        
        if permission_name not in role_permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"You do not have permission: {permission_name}"
            )
        return current_user
    return permission_checker
