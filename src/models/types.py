from datetime import datetime, timezone
from typing import Annotated

from sqlalchemy import String, text
from sqlalchemy.orm import mapped_column

int_pk = Annotated[int, mapped_column(primary_key=True, index=True, autoincrement=True)]

str_email = Annotated[str, mapped_column(String(50))]
str_name = Annotated[str, mapped_column(String(32))]
str_255 = Annotated[str, mapped_column(String(255))]

created_at = Annotated[datetime, mapped_column(server_default=text("TIMEZONE('utc', now())"))]
updated_at = Annotated[datetime, mapped_column(server_default=text("TIMEZONE('utc', now())"),
                                               onupdate=datetime.now(timezone.utc))]
