"""Business logic for users."""

from collections.abc import Sequence

from sqlalchemy.exc import IntegrityError
from sqlmodel.ext.asyncio.session import AsyncSession

from app.exceptions import ConflictError, NotFoundError
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate


class UserService:
    """Coordinates user use-cases and owns the transaction boundary."""

    def __init__(self, session: AsyncSession, repository: UserRepository) -> None:
        self._session = session
        self._repository = repository

    async def create_user(self, data: UserCreate) -> User:
        """Create a new user, enforcing email uniqueness.

        Uniqueness is checked in two layers:

        1. An explicit lookup gives a clear, friendly error for the common case.
        2. The database unique constraint is the authoritative guard against the
           race where two requests pass the check simultaneously; we translate
           the resulting ``IntegrityError`` into the same domain error.
        """
        existing = await self._repository.get_by_email(data.email)
        if existing is not None:
            raise ConflictError(f"A user with email '{data.email}' already exists.")

        user = User(email=data.email, full_name=data.full_name)
        try:
            await self._repository.add(user)
            await self._session.commit()
        except IntegrityError as exc:
            await self._session.rollback()
            raise ConflictError(
                f"A user with email '{data.email}' already exists."
            ) from exc

        await self._session.refresh(user)
        return user

    async def get_user(self, user_id: int) -> User:
        """Return a user by id or raise :class:`NotFoundError`."""
        user = await self._repository.get(user_id)
        if user is None:
            raise NotFoundError("User", user_id)
        return user

    async def list_users(self, *, limit: int, offset: int) -> tuple[Sequence[User], int]:
        """Return a page of users together with the total count."""
        users = await self._repository.list(limit=limit, offset=offset)
        total = await self._repository.count()
        return users, total

    async def delete_user(self, user_id: int) -> None:
        """Delete a user by id.

        Projects owned by the user are removed automatically by the database via
        the ``ON DELETE CASCADE`` foreign key, keeping the data consistent.
        """
        user = await self.get_user(user_id)
        await self._repository.delete(user)
        await self._session.commit()
