from sqlalchemy import Boolean, Column, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import relationship

from .base import BaseModel


class Product(BaseModel):
    """Model entitas produk (sisi Many yang berelasi ke Category via ForeignKey)."""

    __tablename__ = 'products'

    category_id = Column(
        Integer,
        ForeignKey('categories.id', ondelete='RESTRICT'),
        nullable=False,
        index=True,
    )
    name = Column(String(150), nullable=False, index=True)
    sku = Column(String(50), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    price = Column(Numeric(12, 2), nullable=False)
    stock = Column(Integer, nullable=False, default=0)
    is_active = Column(Boolean, default=True, nullable=False)

    # Relasi balik ke Category
    category = relationship('Category', back_populates='products')

    def __repr__(self):
        return (
            f"<Product(id={self.id}, name='{self.name}', "
            f"sku='{self.sku}', category_id={self.category_id})>"
        )
