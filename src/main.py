# from uuid import uuid4
# from fastapi import FastAPI, status, HTTPException, Depends
# from pydantic import BaseModel
# from fastapi.middleware.cors import CORSMiddleware
# from sqlalchemy import create_engine, select
# from sqlalchemy.orm import sessionmaker, DeclarativeBase, Mapped, mapped_column, Session
# from contextlib import asynccontextmanager


# DATABASE_URL = "postgresql+psycopg://postgres:admin@127.0.0.1:5432/postgres"
# engine = create_engine(DATABASE_URL)
# SessionLocal = sessionmaker(bind=engine)

# class Base(DeclarativeBase):
#     id: Mapped[str] = mapped_column(primary_key=True, default=lambda: str(uuid4()))

# class TaskORM(Base):
#     __tablename__ = 'tasks'

#     title: Mapped[str]
#     completed: Mapped[bool] = mapped_column(default=False)


# def get_db():
#      db = SessionLocal()
#      try:
#           yield db
#      finally:
#           db.close()

# @asynccontextmanager
# async def lifespan(_: FastAPI):
#         Base.metadata.create_all(bind=engine)
#         yield

# app = FastAPI(lifespan=lifespan)

# app.add_middleware(
#      CORSMiddleware,
#      allow_origins=["http://localhost:3000"],
#      allow_methods=["*"],
#      allow_headers=["*"]
# )

# class TaskSchema(BaseModel):
#     id: str
#     title: str
#     completed: bool

# class PostTaskSchema(BaseModel):
#     title: str

# class PatchTaskSchema(BaseModel):
#      title: str | None = None
#      completed: bool | None = None


# def convert_taskORM_to_taskSchema(task: TaskORM):
#      return TaskSchema(id=task.id, title=task.title, completed=task.completed)

# @app.post("/tasks", status_code=status.HTTP_201_CREATED)
# def post_task(payload: PostTaskSchema, db: Session = Depends(get_db)) -> TaskSchema:
#      task = TaskORM(title=payload.title, completed=False)

#      db.add(task)
#      db.commit()
#      db.refresh(task)
#      return convert_taskORM_to_taskSchema(task=task)

# @app.get("/tasks")
# def get_task(db: Session = Depends(get_db)) -> list[TaskSchema]:
#      tasks = db.scalars(select(TaskORM)).all()
#      return [convert_taskORM_to_taskSchema(task) for task in tasks]

# @app.patch("/tasks/{id}")
# def patch_task(id: str, payload: PatchTaskSchema, db: Session = Depends(get_db)) -> TaskSchema:
#      task = db.get(TaskORM, id)
#      if task is None:
#           raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Задача не найдена")
#      if payload.title is not None:
#           task.title = payload.title
#      if payload.completed is not None:
#           task.completed = payload.completed

    
#      db.commit()
#      db.refresh(task)
     
#      return convert_taskORM_to_taskSchema(task)

# @app.delete("/tasks/{id}", status_code=status.HTTP_204_NO_CONTENT)
# def delete_task(id: str, db: Session = Depends(get_db)):
#      task = db.get(TaskORM, id)

#      if task is None:
#           raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Задача не найдена")
     
#      db.delete(task)
#      db.commit()
#      return

# #<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< TASKS


# #CATEGORIES >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

# class CategoryORM(Base):
#      __tablename__ = "categories"
#      name: Mapped[str]

# class CategorySchema(BaseModel):
#      id: str
#      name: str

# def convert_CategoryORM_to_CategorySchema(category: CategoryORM):
#      return CategorySchema(id=category.id, name=category.name)

# class PPCategorySchema(BaseModel):
#      name: str


# @app.post("/categories", status_code=status.HTTP_201_CREATED)
# def create_category(payload: PPCategorySchema, db: Session = Depends(get_db)) -> CategorySchema:
#      category = CategoryORM(name=payload.name)
#      db.add(category)
#      db.commit()
#      db.refresh(category)
#      return convert_CategoryORM_to_CategorySchema(category)

# @app.get("/categories")
# def get_categories(db: Session = Depends(get_db)) -> list[CategorySchema]:
#      categories = db.scalars(select(CategoryORM)).all()
#      return [convert_CategoryORM_to_CategorySchema(category) for category in categories]

# @app.patch("/categories/{id}")
# def patch_category(id: str, payload: PPCategorySchema, db: Session = Depends(get_db)) -> CategorySchema:
#      category = db.get(CategoryORM, id)
#      if category is None:
#           raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена")
#      category.name = payload.name

#      db.commit()
#      db.refresh(category)
#      return convert_CategoryORM_to_CategorySchema(category=category)

# @app.delete("/categories/{id}", status_code=status.HTTP_204_NO_CONTENT)
# def delete_category(id: str, db: Session = Depends(get_db)):
#      category = db.get(CategoryORM, id)
#      if category is None:
#           raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена")
#      db.delete(category)
#      db.commit()
#      return
import logging

from src.api.router import api_router
from src.core.config import get_settings
from src.core.logging import configure_logging

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware


configure_logging()


settings = get_settings()
app = FastAPI()
logger = logging.getLogger("app.middleware")


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)


app.state.request_count = 0


@app.middleware("http")
async def log_request(request: Request, call_next) -> Response:
    app.state.request_count += 1
    current_num = app.state.request_count

    try:
        response: Response = await call_next(request)
    except Exception:
        logger.exception(
            "[#%d] Request failed %s %s", current_num, request.method, request.url.path
        )
        raise
    response.headers["X-Request-Number"] = str(current_num)

    logger.info(
        "[#%d] %s %s -> %s", current_num, request.method, request.url.path, response.status_code
    )
    return response

app.include_router(api_router)
