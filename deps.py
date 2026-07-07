from dataclasses import dataclass
import httpx

@dataclass
class Deps:
    http: httpx.AsyncClient
    user_id: int