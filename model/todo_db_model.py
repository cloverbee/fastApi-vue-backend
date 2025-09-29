from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class TodoDB(Base):
    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    completed = Column(Boolean, default=False)
    # 外键必须指向archives表的id
    archive_id = Column(Integer, ForeignKey("archives.id"), nullable=True)

    # 与ArchiveDB的todos属性关联（不使用backref，避免自动创建）
    archive = relationship(
        "ArchiveDB", back_populates="todos"  # 明确关联到ArchiveDB的todos属性
    )
