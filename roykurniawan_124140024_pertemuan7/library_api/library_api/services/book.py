from sqlalchemy.orm import joinedload

from ..models import Book

class BookService:
    @staticmethod
    def get_all(dbsession, search='', author_id=None):
        query = (
            dbsession.query(Book)
            .options(joinedload(Book.author))
            .order_by(Book.id.asc())
        )
        if search:
            pattern = f'%{search}%'
            query = query.filter(
                Book.title.ilike(pattern) | Book.isbn.ilike(pattern)
            )
        if author_id is not None:
            query = query.filter(Book.author_id == author_id)
        return query.all()

    @staticmethod
    def get_by_id(dbsession, book_id):
        return (
            dbsession.query(Book)
            .options(joinedload(Book.author))
            .filter(Book.id == book_id)
            .first()
        )

    @staticmethod
    def get_by_isbn(dbsession, isbn, exclude_id=None):
        query = dbsession.query(Book).filter(Book.isbn == isbn)
        if exclude_id is not None:
            query = query.filter(Book.id != exclude_id)
        return query.first()

    @staticmethod
    def create(dbsession, data):
        book = Book(**data)
        dbsession.add(book)
        dbsession.flush()
        dbsession.refresh(book)
        return book

    @staticmethod
    def update(dbsession, book, data):
        for key, value in data.items():
            setattr(book, key, value)
        dbsession.add(book)
        dbsession.flush()
        dbsession.refresh(book)
        return book

    @staticmethod
    def delete(dbsession, book):
        dbsession.delete(book)
        dbsession.flush()