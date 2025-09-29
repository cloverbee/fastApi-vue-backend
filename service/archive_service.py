from dto.todo_dto import ArchiveCreateRequestDto
from models.archive import Archive
from datetime import datetime
from service.todo_service import TodoService  # 导入TodoService
from typing import List
from repository.archive_repo import ArchiveRepository


class ArchiveService:
    # 1. 修复：接收仓库参数（与依赖注入匹配）
    def __init__(self, archive_repo: ArchiveRepository):
        self.archive_repo = archive_repo  # 数据库仓库实例
        # 移除内存存储（改用数据库）
        # self.archive_repository = {}
        # self.curr_idx = 0

    def create_archive(self, todo_service: TodoService) -> Archive:
        current_todos = todo_service.get_todolist()
        archive_name = f"存档-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

        # 使用创建专用的DTO，只传递name
        create_dto = ArchiveCreateRequestDto(name=archive_name)
        new_archive = self.archive_repo.create(
            create_dto
        )  # 仓库方法需接收ArchiveCreateRequestDto

        # 添加任务到存档（不变）
        for todo in current_todos:
            self.archive_repo.add_todo_to_archive(new_archive.id, todo.id)

        todo_service.clear_todolist()
        return self.archive_repo.get_by_id(new_archive.id)  # 返回的是包含所有字段的Archive对象

    def get_archive(self) -> List[Archive]:
        """获取所有存档（从数据库查询）"""
        return self.archive_repo.get_all()

    def delete_archive(self, archive_id: int) -> bool:
        """删除存档（可在此添加业务逻辑，如检查是否有未完成的关联任务）"""
        # 示例：删除前检查是否有任务关联（可选）
        archive = self.archive_repo.get_by_id(archive_id)
        if not archive:
            return False  # 存档不存在

        # 可选：如果有业务规则（如不允许删除有任务的存档）
        if archive.todos:
            raise ValueError("无法删除包含任务的存档，请先移除关联任务")

        # 调用仓库层执行删除
        return self.archive_repo.delete(archive_id)
