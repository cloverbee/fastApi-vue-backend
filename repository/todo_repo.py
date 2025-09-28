# repository/todo_repo.py
from typing import List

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

    def get_all(self) -> List[Todo]:
        # Query all from database
        db_todos = self.db.query(TodoDB).all()
        # Convert to business entities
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
