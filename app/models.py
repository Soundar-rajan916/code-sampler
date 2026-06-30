from pydantic import BaseModel, Field, HttpUrl


class RawDocumentation(BaseModel):
    page_title: str = Field(min_length=1)
    url: HttpUrl
    headings: list[str]
    paragraphs: list[str]
    code_examples: list[str]


class CodeExample(BaseModel):
    title: str = Field(min_length=1)
    language: str = Field(min_length=1)
    code: str = Field(min_length=1)


class CodeExtractionResponse(BaseModel):
    code_examples: list[CodeExample]
    message: str | None = None
