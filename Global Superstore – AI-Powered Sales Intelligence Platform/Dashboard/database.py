
from pathlib import Path
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, text


PROJECT_DIR = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_DIR / ".env")


DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    database=os.getenv("DB_NAME")
)


engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)


def test_connection():

    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT DATABASE()")
        )

        print("Connected database:", result.scalar())


def show_tables():

    with engine.connect() as connection:

        result = connection.execute(
            text("SHOW TABLES")
        )

        print("\nAvailable tables:")

        for row in result:
            print(row[0])

if __name__ == "__main__":

    test_connection()
    show_tables()
    
