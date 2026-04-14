from fastapi import APIRouter, Depends
from starlette import status

from app.api.dependencies import get_ask_service
from app.application.dtos import AskCommand
from app.application.services.ask_service import AskService
from app.schemas.ask import AskRequest, AskResponse
from app.schemas.ask_interaction import AskInteractionDetailResponse

router = APIRouter()


@router.get('/health')
def health() -> dict[str, str]:
    return {'status': 'ok'}


@router.post('/ask', response_model=AskResponse, status_code=status.HTTP_201_CREATED)
def ask_question(
    payload: AskRequest,
    ask_service: AskService = Depends(get_ask_service),
) -> AskResponse:
    command = AskCommand(question=payload.question)
    obj_id = ask_service.build_answer(command)
    result = ask_service.get_ask_data(obj_id)
    return AskResponse.from_result(result)


@router.get('/interactions/', response_model=list[AskInteractionDetailResponse])
def get_all_interactions(
    ask_service: AskService = Depends(get_ask_service),
) -> list[AskInteractionDetailResponse]:
    result = ask_service.get_all_interactions()
    return [AskInteractionDetailResponse.from_result(obj) for obj in result]


@router.get('/interactions/{interaction_id}', response_model=AskInteractionDetailResponse)
def get_interaction(
    interaction_id: int,
    ask_service: AskService = Depends(get_ask_service),
) -> AskInteractionDetailResponse:
    result = ask_service.get_interaction(interaction_id)
    return AskInteractionDetailResponse.from_result(result)
