from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class ArchiveDB(Base):
    """Archive数据库模型（主表）：一个存档可以包含多个任务"""

    __tablename__ = "archives"

    # 存档基本字段
    id = Column(Integer, primary_key=True, index=True)  # 存档唯一标识
    name = Column(String, index=True, nullable=False)  # 存档名称（非空）
    created_at = Column(
        DateTime, default=datetime.utcnow, nullable=False  # 默认值为当前UTC时间
    )  # 存档创建时间

    # 1对多关联：一个存档包含多个任务
    # cascade="all, delete-orphan" 表示删除存档时，自动删除其关联的所有任务
    todos = relationship(
        "TodoDB",
        back_populates="archive",  # 与TodoDB中的archive字段关联
        cascade="all, delete-orphan",
    )
