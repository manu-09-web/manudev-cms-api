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
