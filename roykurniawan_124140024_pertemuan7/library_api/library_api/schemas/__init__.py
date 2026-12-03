from .author_schema import AuthorSchema
from .book_schema import BookSchema

author_schema = AuthorSchema()
authors_schema = AuthorSchema(many=True)
author_update_schema = AuthorSchema(partial=True)

book_schema = BookSchema()
books_schema = BookSchema(many=True)
book_update_schema = BookSchema(partial=True)

__all__ = [
    'AuthorSchema',
    'BookSchema',
    'author_schema',
    'authors_schema',
    'author_update_schema',
    'book_schema',
    'books_schema',
    'book_update_schema',
]