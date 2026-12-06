"""Repositorio de cursos."""

from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.course import Course, CourseEnrollment

from app.utils.search import like_any

class CourseRepository:
    async def get_by_id(self, db: AsyncSession, course_id: int) -> Course | None:
        r = await db.execute(select(Course).where(Course.id == course_id))
        return r.scalar_one_or_none()

    async def list_by_ids(self, db: AsyncSession, ids: list[int]) -> Sequence[Course]:
        if not ids:
            return []
        r = await db.execute(select(Course).where(Course.id.in_(ids)).order_by(Course.id))
        return r.scalars().all()

    @staticmethod
    def _search_filter(search: str | None):
        if not search:
            return None
        return like_any(search, Course.title, Course.description)

    async def list(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        teacher_id: int | None = None,
        status: str | None = None,
        search: str | None = None,
    ) -> Sequence[Course]:
        q = select(Course)
        if teacher_id is not None:
            q = q.where(Course.teacher_id == teacher_id)
        if status is not None:
            q = q.where(Course.status == status)
        condition = self._search_filter(search)
        if condition is not None:
            q = q.where(condition)
        q = q.order_by(Course.id.desc()).offset(skip).limit(limit)
        r = await db.execute(q)
        return r.scalars().all()

    async def count(
        self,
        db: AsyncSession,
        *,
        teacher_id: int | None = None,
        status: str | None = None,
        search: str | None = None,
    ) -> int:
        q = select(func.count(Course.id))
        if teacher_id is not None:
            q = q.where(Course.teacher_id == teacher_id)
        if status is not None:
            q = q.where(Course.status == status)
        condition = self._search_filter(search)
        if condition is not None:
            q = q.where(condition)
        r = await db.execute(q)
        return r.scalar_one()

    async def list_for_student(
        self,
        db: AsyncSession,
        user_id: int,
        *,
        status: str,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
    ) -> Sequence[Course]:
        q = (
            select(Course)
            .join(CourseEnrollment, CourseEnrollment.course_id == Course.id)
            .where(
                CourseEnrollment.user_id == user_id,
                Course.status == status,
            )
        )
        condition = self._search_filter(search)
        if condition is not None:
            q = q.where(condition)
        q = q.order_by(Course.id.desc()).offset(skip).limit(limit)
        r = await db.execute(q)
        return r.scalars().all()

    async def count_for_student(
        self,
        db: AsyncSession,
        user_id: int,
        *,
        status: str,
        search: str | None = None,
    ) -> int:
        q = (
            select(func.count(Course.id))
            .join(CourseEnrollment, CourseEnrollment.course_id == Course.id)
            .where(
                CourseEnrollment.user_id == user_id,
                Course.status == status,
            )
        )
        condition = self._search_filter(search)
        if condition is not None:
            q = q.where(condition)
        r = await db.execute(q)
        return r.scalar_one()

    async def create(
        self,
        db: AsyncSession,
        *,
        title: str,
        description: str | None,
        certificate_type_id: int | None,
        teacher_id: int | None,
        status: str,
        preset_image: str | None = None,
    ) -> Course:
        c = Course(
            title=title,
            description=description,
            certificate_type_id=certificate_type_id,
            teacher_id=teacher_id,
            status=status,
            preset_image=preset_image,
        )
        db.add(c)
        await db.flush()
        await db.refresh(c)
        return c

    async def update(self, db: AsyncSession, course: Course, fields: dict[str, object]) -> Course:
        allowed = {"title", "description", "certificate_type_id", "teacher_id", "status", "image_url", "preset_image"}
        for k, v in fields.items():
            if k in allowed:
                setattr(course, k, v)
        await db.flush()
        await db.refresh(course)
        return course

    async def delete(self, db: AsyncSession, course: Course) -> None:
        await db.delete(course)


course_repository = CourseRepository()
