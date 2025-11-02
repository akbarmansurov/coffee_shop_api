import asyncio

import typer
from sqlalchemy import select

app = typer.Typer(help="Managment commands")


@app.command("createsuperuser")
def create_superuser():
    import getpass

    email = input("Email: ").strip().lower()
    password = getpass.getpass("Password: ").strip()
    asyncio.run(_create_admin(email, password))


async def _create_admin(email: str, password: str):

    from src.core.database import async_session
    from src.core.security import get_password_hash
    from src.user.enums import UserRole
    from src.user.models import UserModel

    async with async_session() as session:
        exists = await session.scalar(select(UserModel).where(UserModel.email == email))
        if exists:
            print(f"User with {email} already exists")
            return
        admin = UserModel(
            email=email,
            password_hash=await get_password_hash(password),
            role=UserRole.admin,
            is_verified=True,
        )
        session.add(admin)
        await session.commit()
        print(f"Admin {email} created successfully")


if __name__ == "__main__":
    app()
