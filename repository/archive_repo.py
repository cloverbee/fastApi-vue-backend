from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from models.archive import Archive  # Archive 业务实体
from model.archive_db_model import ArchiveDB  # Archive 数据库模型
from model.todo_db_model import TodoDB  # Todo 数据库模型
from dto.todo_dto import ArchiveCreateRequestDto  # 存档创建DTO
from models.todo import Todo
from sqlalchemy.orm import selectinload  # 替换joinedload


class ArchiveRepository:
    def __init__(self, db: Session):
        self.db = db  # 数据库会话（从依赖注入获取）

    def create(self, request_dto: ArchiveCreateRequestDto) -> Archive:
        """创建新存档（初始不包含任何任务）"""
        # 将 DTO 转换为数据库模型
        db_archive = ArchiveDB(
            name=request_dto.name,
            # created_at 会使用模型中定义的默认值（当前时间）
        )
        self.db.add(db_archive)
        self.db.commit()
        self.db.refresh(db_archive)

        # 转换为业务实体（初始 todos 为空列表）
        return Archive(
            id=db_archive.id,
            name=db_archive.name,
            created_at=db_archive.created_at.isoformat(),  # 转换为字符串
            todos=[],
        )

    # 修复get_by_id，强制刷新会话
    def get_by_id(self, archive_id: int) -> Optional[Archive]:
        # 强制清除会话缓存（关键！）
        self.db.expire_all()

        # 用selectinload加载关联
        stmt = (
            select(ArchiveDB)
            .where(ArchiveDB.id == archive_id)
            .options(selectinload(ArchiveDB.todos))
        )
        db_archive = self.db.execute(stmt).scalars().unique().first()

        if not db_archive:
            return None

        # 调试：打印最终加载结果
        print(f"存档 {archive_id} 最终加载的任务数：{len(db_archive.todos)}")
        return Archive(
            id=db_archive.id,
            name=db_archive.name,
            created_at=db_archive.created_at.isoformat(),
            todos=[
                Todo(id=todo.id, title=todo.title, completed=todo.completed)
                for todo in db_archive.todos
            ],
        )

        # 3. 查询所有存档

    def get_all(self) -> List[Archive]:
        """查询所有存档及关联任务，修复唯一性错误"""
        stmt = select(ArchiveDB).options(joinedload(ArchiveDB.todos))  # 加载一对多关联的todos

        # 关键修复：添加unique()确保结果唯一性
        db_archives = self.db.execute(stmt).scalars().unique().all()

        return [
            Archive(
                id=archive.id,
                name=archive.name,
                created_at=archive.created_at.isoformat(),
                todos=[
                    Todo(id=todo.id, title=todo.title, completed=todo.completed)
                    for todo in archive.todos
                ],
            )
            for archive in db_archives
        ]

    # 关键修复：关联任务时，强制将会话与任务绑定
    def add_todo_to_archive(self, archive_id: int, todo_id: int) -> bool:
        try:
            # 1. 查询存档（确保在当前会话中）
            archive = (
                self.db.execute(select(ArchiveDB).where(ArchiveDB.id == archive_id))
                .scalars()
                .first()
            )
            if not archive:
                print(f"存档 {archive_id} 不存在")
                return False

            # 2. 查询任务，并强制合并到当前会话（关键！）
            # merge() 确保任务对象被当前会话跟踪
            todo = self.db.merge(
                self.db.execute(select(TodoDB).where(TodoDB.id == todo_id))
                .scalars()
                .first()
            )
            if not todo:
                print(f"任务 {todo_id} 不存在")
                return False

            # 3. 更新关联并提交
            todo.archive_id = archive_id
            # self.db.commit()
            self.db.flush()
            # 刷新任务，确保会话中的对象已更新
            # self.db.refresh(todo)
            print(f"任务 {todo_id} 已关联到存档 {archive_id}，当前会话已跟踪")

            # 4. 打印数据库中实际存储的记录（关键：验证数据是否真的写入）
            print("\n===== 数据库实际存储验证 =====")

            # 打印当前任务的最新数据（从数据库重新查询）
            updated_todo = (
                self.db.execute(select(TodoDB).where(TodoDB.id == todo_id))
                .scalars()
                .first()
            )
            print(f"任务表(todos)中ID={todo_id}的记录：")
            print(f"  id: {updated_todo.id}")
            print(f"  title: {updated_todo.title}")
            print(f"  completed: {updated_todo.completed}")
            print(f"  archive_id: {updated_todo.archive_id} （应等于存档ID {archive_id}）")

            # 打印当前存档的基本信息（验证存档存在）
            print(f"\n存档表(archives)中ID={archive_id}的记录：")
            print(f"  id: {archive.id}")
            print(f"  name: {archive.name}")
            return True

        except Exception as e:
            self.db.rollback()
            print(f"关联失败：{str(e)}")
            return False

    def delete(self, archive_id: int) -> bool:
        """从数据库中删除存档"""
        archive = (
            self.db.execute(select(ArchiveDB).where(ArchiveDB.id == archive_id))
            .scalars()
            .first()
        )

        if not archive:
            print("no archive")
            return False

        self.db.delete(archive)
        self.db.commit()
        return True
