from datetime import datetime

from pydantic import BaseModel, Field


class AjustesBlog(BaseModel):
    """Lo que el Generador usa para armar el blog público."""
    title: str = Field(default="manu.dev · blog", min_length=1, max_length=80)
    description: str = Field(default="Lo que voy aprendiendo en la carrera.", max_length=200)
    author: str = Field(default="Manuel Herrera", max_length=80)
    theme_template_id: str | None = None
    github_url: str | None = None
    linkedin_url: str | None = None
    portfolio_url: str | None = None


class Construccion(BaseModel):
    """Estado de la última vez que el Generador armó y subió el blog."""
    build_id: str
    status: str
    started_at: datetime | None = None
    finished_at: datetime | None = None
    url: str | None = None
    pages: int | None = None
    error: str | None = None


class Imagen(BaseModel):
    url: str
    pathname: str
    size: int
