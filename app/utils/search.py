"""Búsqueda insensible a mayúsculas y acentos (portable SQLite/PostgreSQL)."""
from __future__ import annotations

from sqlalchemy import func, or_

_ACCENT_PAIRS = (
    ("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ü", "u"), ("ñ", "n"),
    ("Á", "a"), ("É", "e"), ("Í", "i"), ("Ó", "o"), ("Ú", "u"), ("Ü", "u"), ("Ñ", "n"),
)
_TRANSLATION = str.maketrans("áéíóúüñÁÉÍÓÚÜÑ", "aeiouunaeiouun")


def normalize_term(term: str) -> str:
    """Minúsculas y sin acentos, para comparar contra accent_insensitive."""
    return term.translate(_TRANSLATION).lower().strip()


def accent_insensitive(column):
    """Columna lista para comparar sin acentos ni mayúsculas."""
    expression = column
    for accented, plain in _ACCENT_PAIRS:
        expression = func.replace(expression, accented, plain)
    return func.lower(expression)


def like_any(term: str, *columns, prefix: bool = False):
    """OR de LIKE insensible a acentos/mayúsculas sobre varias columnas."""
    normalized = normalize_term(term)
    pattern = f"{normalized}%" if prefix else f"%{normalized}%"
    return or_(*[accent_insensitive(column).like(pattern) for column in columns])
