import os
from datetime import date, timedelta
from dotenv import load_dotenv
from sqlalchemy import (URL,
    create_engine,
    Column,
    Integer,
    String,
    Date,
)

from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()
# PostgreSQL connection
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

#DB Connection & engine creation
database_url = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
)
engine = create_engine(database_url)

Base = declarative_base()


# Dimension table
class DimDate(Base):
    __tablename__ = "dim_date"
    __table_args__ = {"schema": "edw"}

    date_key = Column(Integer, primary_key=True)
    full_date = Column(Date, nullable=False, unique=True)

    day = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    month_name = Column(String(20), nullable=False)
    quarter = Column(String(20), nullable=False)
    year = Column(Integer, nullable=False)
    fiscal_quarter = Column(String(20), nullable=False)
    day_of_week = Column(Integer, nullable=False)
    week_number = Column(Integer, nullable=False)

Base.metadata.drop_all(
    engine,
    tables=[DimDate.__table__]
)


# Create table
Base.metadata.create_all(engine)


# Date range
start_date = date(2009, 1, 1)
end_date = date(2026, 12, 31)

Session = sessionmaker(bind=engine)
session = Session()


# Generate date dimension records
current_date = start_date

while current_date <= end_date:

    date_key = int(current_date.strftime("%Y%m%d"))

    record = DimDate(
        date_key=date_key,
        full_date=current_date,

        day=current_date.day,
        month=current_date.month,
        month_name=current_date.strftime("%B"),

        quarter="Q"+str((current_date.month - 1) // 3 + 1),
        year=current_date.year,
        fiscal_quarter="F"+str((current_date.month - 1) // 3 + 1)+"_"+str(current_date.year),

        # Monday = 1, Sunday = 7
        day_of_week=current_date.isoweekday(),

        # ISO week number
        week_number=current_date.isocalendar()[1],
    )

    session.add(record)

    current_date += timedelta(days=1)


# Commit records
session.commit()

session.close()

print("dim_date table created and populated successfully.")
