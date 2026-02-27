from typing import Literal

from pydantic import AliasChoices, BaseModel, ConfigDict, Field

from chutes_proxy.config import settings


class ImageReq(BaseModel):
    model_config = ConfigDict(extra="ignore")

    prompt: str = Field(min_length=1, validation_alias=AliasChoices("prompt", "input"))
    size: str = Field(default=settings.default_image_size)
    n: int = Field(default=1, ge=1)
    response_format: Literal["url", "b64_json"] = Field(default="b64_json")
