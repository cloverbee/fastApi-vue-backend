# model/todo_db_model.py (new file for database models)
from sqlalchemy import Column, Integer, String, Boolean
from database import Base  # Import the Base class from your database setup


class TodoDB(Base):
    """SQLAlchemy ORM模型：映射到数据库中的todos表"""

    __tablename__ = "todos"  # 数据库表名

    # 表字段定义（与业务实体对应，但包含数据库特定配置）
    id = Column(Integer, primary_key=True, index=True)  # 主键，索引
    title = Column(String, index=True, nullable=False)  # 任务标题，非空
    completed = Column(Boolean, default=False)  # 完成状态，默认未完成
