from sqlalchemy import Boolean, Column, String, Text
from sqlalchemy.orm import relationship

from .base import BaseModel


class Category(BaseModel):
    """Model entitas kategori produk (sisi One pada relasi One-to-Many)."""

    __tablename__ = 'categories'

    name = Column(String(100), nullable=False, unique=True)
    slug = Column(String(120), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    # Relasi 1-ke-banyak ke Product
    products = relationship(
        'Product',
        back_populates='category',
        cascade='all, delete-orphan',
    )

    def __repr__(self):
        return f"<Category(id={self.id}, name='{self.name}', slug='{self.slug}')>"
