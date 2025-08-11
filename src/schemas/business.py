from pydantic import BaseModel

from src.schemas.validators import Str255, StrName


class AddBusinessRequest(BaseModel):
    user_id: int

    name: StrName
    description: Str255


UpdateBusinessRequest = AddBusinessRequest
