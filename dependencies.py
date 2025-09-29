from service.archive_service import ArchiveService

# from service.todo_service import TodoService
#
# # 关键修复：创建全局单例服务实例（所有请求共享）
# todo_service_singleton = TodoService()
# archive_service_singleton = ArchiveService()
#
#
# def get_todo_service() -> TodoService:
#     """依赖注入函数：提供TodoService实例"""
#     # 返回单例实例，而非每次创建新实例
#     return todo_service_singleton
#
#

from fastapi import Depends
from sqlalchemy.orm import Session
from service.todo_service import TodoService
from repository.todo_repo import TodoRepository
from repository.archive_repo import ArchiveRepository  # 导入归档仓库

# from service.archive_service import ArchiveService  # 导入归档服务

from database import get_db


def get_todo_repository(db: Session = Depends(get_db)) -> TodoRepository:
    return TodoRepository(db)


def get_todo_service(
    repo: TodoRepository = Depends(get_todo_repository),
) -> TodoService:
    return TodoService(repo)


# 1. 首先定义ArchiveRepository的依赖
def get_archive_repository(
    db: Session = Depends(get_db),  # 依赖数据库会话
) -> ArchiveRepository:
    return ArchiveRepository(db)  # 将数据库会话传入仓库


# 2. 基于仓库依赖定义ArchiveService的依赖
# def get_archive_service(
#     archive_repo: ArchiveRepository = Depends(get_archive_repository)  # 依赖归档仓库
# ) -> ArchiveService:
#     return ArchiveService(archive_repo)  # 将仓库传入服务


def get_archive_service(db: Session = Depends(get_db)) -> ArchiveService:
    repo = ArchiveRepository(db)
    return ArchiveService(repo)  # 确保能正常创建 Service 实例
