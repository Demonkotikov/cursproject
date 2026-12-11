from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.session import get_db
from app.models.profile import Profile

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> Profile:
    cred_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Не удалось проверить учётные данные",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        email: str | None = payload.get("sub")
        if email is None:
            raise cred_exc
    except (JWTError, ValueError):
        raise cred_exc

    result = await db.execute(select(Profile).where(Profile.email == email))
    user = result.scalar_one_or_none()
    if user is None:
        raise cred_exc
    return user


async def get_current_active_user(
    current_user: Profile = Depends(get_current_user),
) -> Profile:
    if not current_user.is_active:
        raise HTTPException(status_code=403, detail="Пользователь заблокирован")
    return current_user


async def get_current_admin(
    current_user: Profile = Depends(get_current_active_user),
) -> Profile:
    if not current_user.role or current_user.role.name != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав. Требуется роль 'admin'.",
        )
    return current_user


def require_role(*allowed_roles: str):
    async def checker(current_user: Profile = Depends(get_current_active_user)) -> Profile:
        if not current_user.role or current_user.role.name not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Доступ запрещён. Требуется роль: {', '.join(allowed_roles)}",
            )
        return current_user
    return checker