from fastapi import APIRouter
from app.schemas import (
    ExtractInteractionRequest,
    ExtractInteractionResponse,
    ExtractedInteraction
)
from app.ai.extraction import extract_interaction

router = APIRouter(
    prefix="/agent",
    tags=["Agent"]
)


@router.post(
    "/extract-interaction",
    response_model=ExtractInteractionResponse
)
def extract(payload: ExtractInteractionRequest):

    try:
        result = extract_interaction(payload.message)

        return ExtractInteractionResponse(
            success=True,
            raw_message=payload.message,
            data=ExtractedInteraction(**result)
        )

    except Exception as e:
        return ExtractInteractionResponse(
            success=False,
            raw_message=payload.message,
            error=str(e)
        )