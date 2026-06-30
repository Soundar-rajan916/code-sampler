from fastapi import APIRouter, Depends, status

from app.config import Settings, get_settings
from app.groq_service import GroqService
from app.models import CodeExtractionResponse, RawDocumentation


router = APIRouter(tags=["code-extraction"])


def get_groq_service(settings: Settings = Depends(get_settings)) -> GroqService:
    return GroqService(settings)


@router.post(
    "/extract-code",
    response_model=CodeExtractionResponse,
    response_model_exclude_none=True,
    status_code=status.HTTP_200_OK,
    summary="Extract executable code examples from scraped documentation JSON",
)
async def extract_code(
    raw_documentation: RawDocumentation,
    service: GroqService = Depends(get_groq_service),
) -> CodeExtractionResponse:
    return await service.extract_code_examples(raw_documentation)
