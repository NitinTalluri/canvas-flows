import os
from typing import TYPE_CHECKING, Optional

from common_prefect_next.blocks.database import TWarehouse, Warehouse
from common_prefect_next.blocks.environment import Env, TEnv

if TYPE_CHECKING:
    from sqlalchemy import Engine


class Settings:
    env: TEnv
    warehouse: TWarehouse
    debug: bool

    def __init__(self, env: TEnv | Env, warehouse: TWarehouse | Warehouse) -> None:
        self.env = Env(env).value
        self.warehouse = Warehouse(warehouse).value
        self.db_url = self.get_db_url_()
        self.db_schema = self.get_db_schema_()
        self.debug = os.getenv("DEBUG", "false").lower() == "true"

    def get_db_schema_(self) -> str:
        from common_prefect_next.tasks.db import get_db_schema

        return get_db_schema(self.env, schema=None)

    def get_db_url_(self) -> str:
        from common_prefect_next.tasks.db import get_db_url

        return get_db_url(env=self.env, warehouse=self.warehouse)

    def get_engine(
        self, db_url: Optional[str] = None, **session_kwargs: dict
    ) -> "Engine":
        from common_prefect_next.tasks.db import get_engine

        return get_engine(
            db_url if db_url is not None else self.db_url, **session_kwargs
        )
