from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship

from .meta import Base

class Book(Base):
    __tablename__ = 'books'

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    isbn = Column(String(32), nullable=False, unique=True)
    published_year = Column(Integer, nullable=False)
    stock = Column(Integer, nullable=False, default=0)
    author_id = Column(
        Integer,
        ForeignKey('authors.id', ondelete='CASCADE'),
        nullable=False,
    )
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

    author = relationship('Author', back_populates='books')

    def to_dict(self, include_author=True):
        data = {
            'id': self.id,
            'title': self.title,
            'isbn': self.isbn,
            'published_year': self.published_year,
            'stock': self.stock,
            'author_id': self.author_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_author and self.author is not None:
            data['author'] = {
                'id': self.author.id,
                'name': self.author.name,
                'email': self.author.email,
            }
        return data