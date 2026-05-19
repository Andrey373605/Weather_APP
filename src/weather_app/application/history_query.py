from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class HistoryFilters:
    city_name: str | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None


@dataclass(frozen=True, slots=True)
class Pagination:
    page: int = 1
    page_size: int = 10

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size
