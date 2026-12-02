from pydantic import BaseModel


class Imagen(BaseModel):
    """Una imagen ya subida a Vercel Blob."""
    url: str
    pathname: str
    size: int
