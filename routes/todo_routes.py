from fastapi import APIRouter, Depends, status, HTTPException
from dto.todo_dto import (
    TodoCreateRequestDto,
    TodoCreateResponseDto,
    ChangeStateRequestDto,
)
from dependencies import get_todo_service
from service.todo_service import TodoService
from typing import List, Annotated

# 创建路由实例，统一前缀和标签
router = APIRouter(prefix="/todos", tags=["todos"])  # 用于API文档分组


@router.post(
    "", response_model=TodoCreateResponseDto, status_code=status.HTTP_201_CREATED
)  # 创建成功返回201
def create_todo(
    todoRequest: TodoCreateRequestDto,
    todoService: TodoService = Depends(get_todo_service),
) -> TodoCreateResponseDto:
    # 注入服务
    """创建新的Todo任务"""
    # 调用服务层处理业务逻辑
    new_todo = todoService.create_todo(todoRequest)
    return new_todo


@router.get(
    "", response_model=List[TodoCreateResponseDto], status_code=status.HTTP_200_OK
)
def get_todo_list(
    todoService: TodoService = Depends(get_todo_service),
) -> List[TodoCreateResponseDto]:
    todolist = todoService.get_todolist()
    return todolist


# 通过URL路径参数传递ID（RESTful规范）
@router.delete("/{delete_id}", response_model=int, status_code=status.HTTP_200_OK)
def delete_todo(
    delete_id: int, todoService: TodoService = Depends(get_todo_service)
) -> int:
    deleted_id = todoService.delete_todo(delete_id)

    # 如果ID不存在，返回404错误
    if not deleted_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID {delete_id} not found",
        )
    return deleted_id


# # 路径参数：要修改的Todo ID（URL中体现资源）
# @router.put("/{change_status_id}", response_model=int, status_code=status.HTTP_200_OK)
# def change_status(
#     change_status_id: int,
#     completed: bool,
#     todoService: TodoService = Depends(get_todo_service),
# ) -> int:
#     change_status_id = todoService.change_status(change_status_id, completed)
#
#     # 如果ID不存在，返回404错误
#     if not change_status_id:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail=f"Todo with ID {change_status_id} not found",
#         )
#     return change_status_id
@router.put(
    "/{todo_id}",
    response_model=dict,
    status_code=status.HTTP_200_OK,
    summary="更新任务状态",
    description="通过任务ID和查询参数更新任务的完成状态（适配前端调用格式）",
)
def change_todo_status(
    # 路径参数：任务ID（从URL路径中提取）
    todo_id: int,
    # 查询参数：新的完成状态（从URL查询参数?completed=xxx提取）
    # 显式指定查询参数，避免与路径参数混淆
    completed: Annotated[bool, "任务的新状态：true表示完成，false表示未完成"],
    # 依赖注入：获取TodoService实例
    todo_service: TodoService = Depends(get_todo_service),
) -> dict[str, int]:
    """
    更新指定任务的完成状态（适配前端请求格式）：

    - **todo_id**: 路径参数，需要更新的任务ID
    - **completed**: 查询参数，新的状态（true/false）
    - 返回更新成功的任务ID，若任务不存在则返回404错误
    """
    # 1. 构建DTO对象（转换前端参数为服务层所需的格式）
    # 这里将路径参数和查询参数整合为服务层需要的ChangeStateRequestDto
    status_update_dto = ChangeStateRequestDto(todo_id=todo_id, completed=completed)

    # 2. 调用服务层方法执行更新逻辑
    updated_todo_id = todo_service.change_status(status_update_dto)

    # 3. 处理任务不存在的情况
    if not updated_todo_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"任务ID {todo_id} 不存在，无法更新状态"
        )

    # 4. 返回更新成功的任务ID
    return {"id": updated_todo_id}
