from typing import List, Optional

from sqlalchemy import text

from models.todo import Todo  # Your business entity
from dto.todo_dto import TodoCreateRequestDto, ChangeStateRequestDto
from repository.todo_repo import TodoRepository  # New repository layer


class TodoService:
    # 依赖注入：通过构造函数接收仓库 库实例（不再自己管理存储）
    def __init__(self, repo: TodoRepository):
        self.repo = repo  # 使用数据库仓库代替内存字典

    def create_todo(self, requestDto: TodoCreateRequestDto) -> Todo:
        """创建新任务 - 现在通过仓库保存到数据库"""
        return self.repo.create(requestDto)

    def get_todolist(self) -> List[Todo]:
        """获取所有任务 - 从数据库查询询"""
        return self.repo.get_all()

    # def clear_todolist(self) -> bool:
    #     """清空所有任务 - 新增数据库批量除逻辑"""
    #     return self.repo.clear_all()
    # def clear_todolist(self) -> None:
    #     """只删除未关联到任何存档的任务（archive_id 为 None 的任务）"""
    #     # 关键修复：添加条件，只删 archive_id 为 None 的任务
    #     self.repo.delete_by_archive_id(archive_id=None)
    #     print("已清除未关联到任何存档的任务")

    def clear_todolist(self) -> None:
        """只删除未关联到任何存档的任务（当前页面待办）"""
        # 删除前查询任务状态（用text()包裹原生SQL）
        all_todos = self.repo.db.execute(
            text("SELECT id, title, archive_id FROM todos")  # 关键修复：添加text()
        ).fetchall()
        print("删除前所有任务状态：")
        for todo in all_todos:
            print(f"任务ID: {todo.id}, 标题: {todo.title}, 关联存档ID: {todo.archive_id}")

        # 执行删除
        self.repo.delete_by_archive_id(archive_id=None)
        print("已清除未关联到任何存档的任务")

    def delete_todo(self, delete_id: int) -> Optional[int]:
        """删除指定任务 - 从数据库除"""
        if not delete_id:
            return None
        # 调用仓库执行数据库除
        success = self.repo.delete(delete_id)
        return delete_id if success else None

    def change_status(self, change_request: ChangeStateRequestDto) -> Optional[int]:
        """修改任务状态 - 更新数据库记录"""
        todo_id = change_request.todo_id
        new_status = change_request.completed

        if not todo_id:
            return None
        # 调用仓库执行数据库更新
        success = self.repo.update_status(todo_id, new_status)
        return todo_id if success else None


# from typing import List, Optional
# from models.todo import Todo
# from dto.todo_dto import TodoCreateRequestDto
#
#
# class TodoService:
#     def __init__(self):
#         self.todo_repository = {}
#         self.curr_idx = 0
#
#     def create_todo(self, requestDto: TodoCreateRequestDto) -> Todo:
#         # self.todo_repository[self.curr_idx]
#         # = Todo(todoCreateRequestDto.id, todoCreateRequestDto.desc)
#
#         # 1. 生成新ID
#         new_id = self.curr_idx + 1
#         self.curr_idx += 1
#
#         # 2. 创建Todo实体（业务模型）models
#         new_todo = Todo(
#             id=new_id, title=requestDto.title, completed=requestDto.completed
#         )
#
#         # 3. 存储到仓库
#         self.todo_repository[new_id] = new_todo
#         return new_todo
#
#     def get_todolist(self) -> List[Todo]:
#         return list(self.todo_repository.values())
#
#     def clear_todolist(self) -> bool:
#         self.todo_repository = {}
#         return True
#
#     def delete_todo(self, delete_id: int) -> Optional[int]:
#         if not delete_id:
#             return None
#         else:
#             # res = self.todo_repository[delete_id]
#             del self.todo_repository[delete_id]
#             return delete_id
#
#     def change_status(self, change_status_id: int, new_status: bool) -> Optional[int]:
#         if not change_status_id:
#             return None
#         else:
#             self.todo_repository[change_status_id].completed = new_status
#             return change_status_id


#   from typing import Dict
#   from app.models.todo import Todo
#   from app.dtos.todo_dtos import TodoCreateRequestDto
#
#   class TodoService:
#       def __init__(self):
#           self._repository: Dict[int, Todo] = {}  # 模拟数据库存储
#           self._next_id = 0  # 自增ID计数器
#
#       def create_todo(self, request_dto: TodoCreateRequestDto) -> Todo:
#           """
#           创建新的Todo任务
#           :param request_dto: 包含任务描述的请求DTO
#           :return: 创建成功的Todo实体
#           """
#           # 1. 生成新ID
#           new_id = self._next_id
#           self._next_id += 1
#
#           # 2. 创建Todo实体（业务模型）models
#           new_todo = Todo(id=new_id, desc=request_dto.desc)
#
#           # 3. 存储到仓库
#           self._repository[new_id] = new_todo
#
#           return new_todo

#         @app.post("/todos", response_model=TodoResponse,
#           status_code=201)
#         def create_todo(todo: TodoCreateRequestDto,
#           todo_service=Depends(get_todo_service)
#           -> TodoCreateResponseDto:
#             """创建新任务"""
#             global next_id
#             new_todo = {"id": next_id, "title": todo.title,
#             "completed": todo.completed}
#             todo_service.create()
#             todo_service.delete()
#             fake_db.append(new_todo)
#             next_id += 1
#             return new_todo

#     def update():
#         pass
#
#     def delete(self, id: int):
#         del self.todo_repository[id]
#
#     def get(self, id: int) -> Todo:
#         return self.todo_repository.get(id, None)
#
#     def get_all(self) -> List[Todo]:
#         pass
