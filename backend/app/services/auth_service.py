from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.utils.security import hash_password, verify_password, create_access_token


async def register_user(
    db: AsyncSession,
    username: str,
    password: str,
    name: str,
    student_id: str,
    college: str,
    grade: str,
    phone: str,
) -> User:
    # 检查用户名唯一
    result = await db.execute(select(User).where(User.username == username))
    if result.scalar_one_or_none():
        raise ValueError("用户名已存在")

    # 检查学号唯一
    result = await db.execute(select(User).where(User.student_id == student_id))
    if result.scalar_one_or_none():
        raise ValueError("学号已注册")

    user = User(
        username=username,
        password_hash=hash_password(password),
        name=name,
        student_id=student_id,
        college=college,
        grade=grade,
        phone=phone,
        role="student",
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def authenticate_user(db: AsyncSession, username: str, password: str) -> tuple[User, str]:
    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()
    if not user or not verify_password(password, user.password_hash):
        raise ValueError("用户名或密码错误")

    token = create_access_token({"sub": str(user.id), "role": user.role})
    return user, token


async def create_super_admin(db: AsyncSession, username: str, password: str):
    """创建预设超级管理员（幂等）"""
    result = await db.execute(select(User).where(User.username == username))
    if result.scalar_one_or_none():
        return

    admin = User(
        username=username,
        password_hash=hash_password(password),
        name="超级管理员",
        student_id="ADMIN000",
        college="管理部门",
        grade="N/A",
        phone="00000000000",
        role="super_admin",
    )
    db.add(admin)
    await db.commit()
