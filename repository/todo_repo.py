# repository/todo_repo.py
from typing import List

from sqlalchemy import delete
from sqlalchemy.orm import Session
from models.todo import Todo  # Business entity
from model.todo_db_model import TodoDB  # SQLAlchemy ORM model
from dto.todo_dto import TodoCreateRequestDto


class TodoRepository:
    def __init__(self, db: Session):
        self.db = db  # Database session from dependency injection

    def create(self, request_dto: TodoCreateRequestDto) -> Todo:
        # Convert DTO to database model
        db_todo = TodoDB(title=request_dto.title, completed=request_dto.completed)
        self.db.add(db_todo)
        self.db.commit()
        self.db.refresh(db_todo)
        # Convert back to business entity
        return Todo(id=db_todo.id, title=db_todo.title, completed=db_todo.completed)

    # 只显示未关联 archive_id 的todo item
    def get_all(self) -> List[Todo]:
        # 只查询 archive_id 为 None 的任务（未关联到任何存档）
        db_todos = self.db.query(TodoDB).filter(TodoDB.archive_id.is_(None)).all()

        # 转换为业务实体
        return [
            Todo(id=todo.id, title=todo.title, completed=todo.completed)
            for todo in db_todos
        ]

    def clear_all(self) -> bool:
        # Delete all records
        self.db.query(TodoDB).delete()
        self.db.commit()
        return True

    def delete(self, todo_id: int) -> bool:
        # Delete specific record
        todo = self.db.query(TodoDB).filter(TodoDB.id == todo_id).first()
        if not todo:
            return False
        self.db.delete(todo)
        self.db.commit()
        return True

    def update_status(self, todo_id: int, new_status: bool) -> bool:
        # Update completion status
        todo = self.db.query(TodoDB).filter(TodoDB.id == todo_id).first()
        if not todo:
            return False
        todo.completed = new_status
        self.db.commit()
        return True

    def delete_by_archive_id(self, archive_id: int = None) -> None:
        """
        删除指定archive_id的任务：
        - archive_id=None → 删除未关联存档的任务（当前页面待办）
        - archive_id=具体值 → 删除关联到该存档的任务（不常用）
        """
        # 关键：SQL中判断NULL需用 "== None" 或 "is None"，SQLAlchemy会自动转为 "IS NULL"
        delete_stmt = delete(TodoDB).where(TodoDB.archive_id == archive_id)
        result = self.db.execute(delete_stmt)
        self.db.commit()

        # 打印删除数量，验证是否正确删除
        print(f"已删除 {result.rowcount} 个未关联存档的任务")
