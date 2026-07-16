"""Data-access layer for :class:`~app.models.user.User`."""

from collections.abc import Sequence

from sqlmodel import func, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User


class UserRepository:
    """Encapsulates all database operations for users.

    A new instance is created per request, bound to that request's session
    (see :mod:`app.api.deps`). Methods never commit; committing is the caller's
    (service layer) responsibility so multiple operations can share a
    transaction.
    """

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, user: User) -> User:
        """Persist a new user and return it with database-generated fields."""
        self._session.add(user)
        # Flush sends the INSERT so the DB assigns the id / created_at, while the
        # surrounding transaction stays open for the service layer to commit.
        await self._session.flush()
        await self._session.refresh(user)
        return user

    async def get(self, user_id: int) -> User | None:
        """Return the user with ``user_id`` or ``None`` if it does not exist."""
        return await self._session.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        """Return the user with the given email, or ``None``.

        Used to provide a friendly uniqueness check before insertion.
        """
        result = await self._session.exec(select(User).where(User.email == email))
        return result.first()

    async def list(self, *, limit: int, offset: int) -> Sequence[User]:
        """Return a page of users ordered by id (stable pagination)."""
        result = await self._session.exec(
            select(User).order_by(User.id).limit(limit).offset(offset)
        )
        return result.all()

    async def count(self) -> int:
        """Return the total number of users (for pagination metadata)."""
        result = await self._session.exec(select(func.count()).select_from(User))
        return result.one()

    async def delete(self, user: User) -> None:
        """Delete a user; owned projects are removed via ON DELETE CASCADE."""
        await self._session.delete(user)
        await self._session.flush()
