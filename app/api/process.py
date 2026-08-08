from fastapi import APIRouter

from app.schemas.task import TaskRequest
from app.coordinator.coordinator import Coordinator

router = APIRouter()

coordinator = Coordinator()


@router.post("/process")
def process_task(request: TaskRequest):

    result = coordinator.process(request.task)

    return result