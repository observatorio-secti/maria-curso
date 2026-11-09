from http import HTTPStatus

from fastapi import APIRouter

from observatorio_maria.schemas import HealthCheck

router = APIRouter(prefix='/health', tags=['health'])


@router.get('', status_code=HTTPStatus.OK, response_model=HealthCheck)
async def check_health():
    return HealthCheck(status='ok')
