from pydantic import BaseModel, Field
from typing import Optional, List
from dto.todo_dto import TodoCreateRequestDto, TodoCreateResponseDto, ArchiveDto
from dto.state_dto import ChangeStateRequestDto  # Assuming this is in a separate file


# ------------------------------
# Todo Schemas (extending DTOs with API-specific details)
# ------------------------------
class TodoCreateRequestSchema(TodoCreateRequestDto):
    """API schema for creating a new todo (request body)"""

    title: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Title of the todo item (required, 1-100 characters)",
    )
    completed: Optional[bool] = Field(
        False, description="Completion status of the todo (default: False)"
    )


class TodoCreateResponseSchema(TodoCreateResponseDto):
    """API schema for returning a created todo (response body)"""

    id: int = Field(..., description="Unique identifier for the todo (auto-generated)")

    class Config:
        from_attributes = True  # Enable ORM model conversion


class TodoUpdateRequestSchema(BaseModel):
    """API schema for updating a todo (partial updates)"""

    title: Optional[str] = Field(
        None,
        min_length=1,
        max_length=100,
        description="New title for the todo (optional, 1-100 characters)",
    )
    completed: Optional[bool] = Field(
        None, description="New completion status (optional)"
    )


class TodoResponseSchema(TodoCreateResponseSchema):
    """API schema for returning a single todo (detailed view)"""

    # Inherits all fields from TodoCreateResponseSchema (id, title, completed)
    pass


# ------------------------------
# Archive Schemas
# ------------------------------
class ArchiveCreateRequestSchema(BaseModel):
    """API schema for creating a new archive"""

    name: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Name of the archive (required, 1-50 characters)",
    )


class ArchiveResponseSchema(ArchiveDto):
    """API schema for returning an archive with its todos"""

    id: int = Field(..., description="Unique identifier for the archive")
    name: str = Field(..., description="Name of the archive")
    created_at: str = Field(..., description="Creation timestamp (ISO format)")
    todos: List[TodoResponseSchema] = Field(
        ..., description="List of todos in this archive"
    )

    class Config:
        from_attributes = True  # Enable ORM model conversion
        # The Config class with from_attributes = True
        # allows seamless conversion from SQLAlchemy ORM models
        # to Pydantic schemas in responses.


# ------------------------------
# State Change Schema (extending existing DTO)
# ------------------------------
class ChangeStateRequestSchema(ChangeStateRequestDto):
    """API schema for changing todo completion state"""

    todo_id: int = Field(
        ..., gt=0, description="ID of the todo to update (must be positive)"
    )
    completed: bool = Field(..., description="New completion state (True/False)")
