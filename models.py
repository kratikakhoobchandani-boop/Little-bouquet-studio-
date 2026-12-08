from dataclasses import dataclass
from datetime import datetime, timezone
import json

@dataclass
class Bouquet:
    public_id: str
    created_at: str
    config: dict

    @classmethod
    def from_row(cls, row):
        return cls(row["public_id"], row["created_at"], json.loads(row["config_json"]))

    @staticmethod
    def timestamp():
        return datetime.now(timezone.utc).isoformat()
