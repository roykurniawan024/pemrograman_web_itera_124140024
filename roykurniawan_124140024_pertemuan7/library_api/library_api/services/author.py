from ..models import Author

class AuthorService:
    @staticmethod
    def get_all(dbsession, search=''):
        query = dbsession.query(Author).order_by(Author.id.asc())
        if search:
            pattern = f'%{search}%'
            query = query.filter(
                Author.name.ilike(pattern) | Author.email.ilike(pattern)
            )
        return query.all()

    @staticmethod
    def get_by_id(dbsession, author_id):
        return dbsession.get(Author, author_id)

    @staticmethod
    def get_by_email(dbsession, email, exclude_id=None):
        query = dbsession.query(Author).filter(Author.email == email)
        if exclude_id is not None:
            query = query.filter(Author.id != exclude_id)
        return query.first()

    @staticmethod
    def create(dbsession, data):
        author = Author(**data)
        dbsession.add(author)
        dbsession.flush()
        dbsession.refresh(author)
        return author

    @staticmethod
    def update(dbsession, author, data):
        for key, value in data.items():
            setattr(author, key, value)
        dbsession.add(author)
        dbsession.flush()
        dbsession.refresh(author)
        return author

    @staticmethod
    def delete(dbsession, author):
        dbsession.delete(author)
        dbsession.flush()