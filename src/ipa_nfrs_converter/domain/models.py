from abc import ABC, abstractmethod

from pydantic import BaseModel, Field


class Requirement(BaseModel):
    """ドメインエンティティ: 要求項目"""

    id: str
    requirement: str
    is_duplicate: bool
    is_important: bool
    levels: dict[str, str]
    ops_cost_impact: str | None = None
    notes: str | None = None


class SmallCategory(BaseModel):
    """ドメインエンティティ: 小項目"""

    name: str
    description: str
    requirements: list[Requirement] = Field(default_factory=list)


class MediumCategory(BaseModel):
    """ドメインエンティティ: 中項目"""

    name: str
    small_categories: list[SmallCategory] = Field(default_factory=list)


class LargeCategory(BaseModel):
    """ドメインエンティティ: 大項目 (集約ルート相当)"""

    name: str
    medium_categories: list[MediumCategory] = Field(default_factory=list)


class NFRRepository(ABC):
    """リポジトリのインターフェース"""

    @abstractmethod
    def fetch_all(self) -> list[LargeCategory]:
        pass


class NFROutputPort(ABC):
    """出力ポート (プレゼンター) のインターフェース"""

    @abstractmethod
    def output(self, data: list[LargeCategory]) -> None:
        pass
