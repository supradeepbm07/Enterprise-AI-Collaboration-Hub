from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.schemas.task import TaskRequest
from app.coordinator.coordinator import Coordinator
from app.database.database import get_db
from app.models.task import Task


router = APIRouter()

coordinator = Coordinator()


@router.post("/process")
def process_task(
    request: TaskRequest,
    db: Session = Depends(get_db)
):

    # 1. Create a task record
    new_task = Task(
        task=request.task,
        status="pending"
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    # 2. Execute the agent workflow
    result = coordinator.process(request.task)

    # 3. Mark the task as completed
    new_task.status = "completed"

    db.commit()
    db.refresh(new_task)

    # 4. Return the result
    return {
        "task_id": new_task.id,
        "task": request.task,
        "status": new_task.status,
        "results": result["results"]
    }