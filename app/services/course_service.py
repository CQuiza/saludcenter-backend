"""Listados de cursos según rol."""

from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.course import Course
from app.models.enums import CourseStatus, UserRole
from app.models.user import User
from app.repositories.course_repository import course_repository


class CourseService:
    async def list_for_actor(
        self,
        db: AsyncSession,
        *,
        actor: User | None,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
        public: bool = False,
    ) -> tuple[Sequence[Course], int]:
        """Anónimo: publicados. Estudiante: publicados en los que está inscrito. Staff: todos."""
        published = CourseStatus.published.value

        if public:
            rows = await course_repository.list(
                db,
                skip=skip,
                limit=limit,
                status=published,
                search=search,
            )
            total = await course_repository.count(db, status=published, search=search)
            return rows, total

        if actor is None:
            rows = await course_repository.list(
                db,
                skip=skip,
                limit=limit,
                status=published,
                search=search,
            )
            total = await course_repository.count(db, status=published, search=search)
            return rows, total

        if actor.role in (UserRole.superuser.value, UserRole.admin.value):
            rows = await course_repository.list(db, skip=skip, limit=limit, search=search)
            total = await course_repository.count(db, search=search)
            return rows, total

        if actor.role == UserRole.teacher.value:
            rows = await course_repository.list(
                db,
                skip=skip,
                limit=limit,
                teacher_id=actor.id,
                search=search,
            )
            total = await course_repository.count(db, teacher_id=actor.id, search=search)
            return rows, total

        if actor.role == UserRole.student.value:
            rows = await course_repository.list_for_student(
                db,
                actor.id,
                status=published,
                skip=skip,
                limit=limit,
                search=search,
            )
            total = await course_repository.count_for_student(
                db,
                actor.id,
                status=published,
                search=search,
            )
            return rows, total

        rows = await course_repository.list(
            db,
            skip=skip,
            limit=limit,
            status=published,
            search=search,
        )
        total = await course_repository.count(db, status=published, search=search)
        return rows, total


course_service = CourseService()
