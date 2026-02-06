from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

DEFAULT_STORAGE_PATH = Path(__file__).resolve().parent / "storage.json"


@dataclass
class Storage:
    path: Path = DEFAULT_STORAGE_PATH
    data: dict[str, Any] = field(default_factory=dict)

    def load(self) -> None:
        if not self.path.exists():
            self.data = {"orders": [], "users": {}}
            return
        self.data = json.loads(self.path.read_text(encoding="utf-8"))

    def save(self) -> None:
        self.path.write_text(
            json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def add_order(self, order: dict[str, Any]) -> None:
        self.data.setdefault("orders", []).append(order)
        self.save()

    def update_user_state(self, user_id: int, state: str) -> None:
        users = self.data.setdefault("users", {})
        users[str(user_id)] = {
            "state": state,
            "updated_at": datetime.utcnow().isoformat(),
        }
        self.save()
