from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class ArchiveDB(Base):
    __tablename__ = "archives"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # 与TodoDB的archive属性关联
    todos = relationship("TodoDB", back_populates="archive")  # 明确关联到TodoDB的archive属性
