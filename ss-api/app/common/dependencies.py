from sqlalchemy.orm import Session
from fastapi import Depends
from app.core.database import get_db


def get_current_db(db: Session = Depends(get_db)) -> Session:
    return db
