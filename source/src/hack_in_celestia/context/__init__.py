
from __future__ import annotations

import os
from datetime import timedelta

APP_NAME = "天空岛监测终端"

ISSUER = "Luminoria"

TOKEN_TTL = timedelta(hours=12)

SECRET_KEY: str = os.urandom(32).hex()

PHANES_PASSWORD: str = os.urandom(32).hex()

RESERVED_UIDS = frozenset()

FLAG: str = os.environ.get("FLAG", "flag{INVALID_FLAG_CONTACT_ADMIN}")
os.environ.setdefault("FLAG", FLAG)

BLACK_LIST: tuple[str, ...] = ("'", '"', "lipsum", ".", "[", "{{")
