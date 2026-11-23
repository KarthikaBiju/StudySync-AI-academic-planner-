"""Create all tables.  Run from backend/:  python -m database.init_db"""
from app import create_app
from extensions import db


def init():
    app = create_app()
    with app.app_context():
        db.create_all()
        print("Tables created:", ", ".join(sorted(db.metadata.tables)))


if __name__ == "__main__":
    init()
