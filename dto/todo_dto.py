from pydantic import BaseModel, Field
from typing import Optional  # 新增：导入Optional


class TodoCreateRequestDto(BaseModel):
    """创建任务时的请求体格式  创建Todo的请求DTO：客户端需要提供的字段"""

    title: str  # 任务标题（必传）
    completed: Optional[bool] = False  # 是否完成（可选，默认未完成）


class TodoCreateResponseDto(TodoCreateRequestDto):
    """返回任务时的格式（包含 ID）  创建Todo的响应DTO：返回给客户端的字段"""

    id: int  # 任务唯一标识


class ChangeStateRequestDto(BaseModel):
    """
    DTO for requesting a todo status change.
    Used to transfer data when updating a todo's completion state.
    """

    # ID of the todo item to update (must be a positive integer)
    todo_id: int = Field(
        ...,  # This field is required (cannot be omitted)
        gt=0,  # Validation: must be greater than 0
        description="ID of the todo item to update (positive integer)",
    )

    # New completion status (True = completed, False = incomplete)
    completed: bool = Field(
        ...,  # This field is required
        description="New completion status for the todo (True/False)",
    )

    class Config:
        """Pydantic model configuration"""

        # Enable ORM compatibility (if needed for future use)
        from_attributes = True

        # Example data that will appear in Swagger UI documentation
        json_schema_extra = {"example": {"todo_id": 5, "completed": True}}


# class ArchiveDto(BaseModel):
#     id: int  # 存档唯一标识
#     name: str  # 存档名称
#     created_at: str  # 存档时间
#     todos: list[TodoCreateResponseDto]  # 存档的任务列表


# 1. 创建存档时使用的DTO（只包含需要用户输入的字段）
class ArchiveCreateRequestDto(BaseModel):
    name: str  # 只需要存档名称，其他字段由系统生成


# 2. 返回存档信息时使用的DTO（包含所有字段）
class ArchiveDto(BaseModel):
    id: int  # 存档ID（数据库自增）
    name: str  # 存档名称
    created_at: str  # 存档时间（数据库生成）
    todos: list[TodoCreateResponseDto]  # 存档包含的任务列表

    # 如果需要将DTO转换为字典时包含所有字段，可添加以下配置
    class Config:
        from_attributes = True  # 替代原来的 orm_mode = True


# class TodoCreateRequestDto(BaseModel):
#     """创建Todo的请求DTO：客户端需要提供的字段"""
#     desc: str  # 任务描述（id由系统自动生成，无需客户端提供）
#
# class TodoResponseDto(BaseModel):
#     """创建Todo的响应DTO：返回给客户端的字段"""
#     id: int
#     desc: str
#
#     class Config:
#         orm_mode = True  # 支持从ORM模型或dataclass直接转换
