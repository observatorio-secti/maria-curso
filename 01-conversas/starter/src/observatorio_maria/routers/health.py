from http import HTTPStatus

from fastapi import APIRouter

from observatorio_maria.schemas import HealthCheck

router = APIRouter(prefix='/health', tags=['health'])


# TODO: receba a sessão do banco por Depends(get_session), execute
# SELECT 1 e devolva database='connected'.
@router.get('', status_code=HTTPStatus.OK, response_model=HealthCheck)
async def check_health():
    return HealthCheck(status='ok', database='')
