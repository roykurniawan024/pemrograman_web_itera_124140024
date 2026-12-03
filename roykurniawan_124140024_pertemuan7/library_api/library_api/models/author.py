from sqlalchemy import Column, DateTime, Integer, String, Text, func
from sqlalchemy.orm import relationship

from .meta import Base

class Author(Base):
    __tablename__ = 'authors'

    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    email = Column(String(150), nullable=False, unique=True)
    bio = Column(Text, nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.current_timestamp(),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        nullable=False,
    )

    books = relationship(
        'Book',
        back_populates='author',
        cascade='all, delete-orphan',
    )

    def to_dict(self, include_books=False):
        data = {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'bio': self.bio,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_books:
            data['books'] = [book.to_dict(include_author=False) for book in self.books]
        return data