from dataclasses import Field
from typing import Any, ClassVar, Protocol, Self


class SafeDataProtocol(Protocol):
    __dataclass_fields__: ClassVar[dict[str, Field[Any]]]


class SafeModelMapperProtocol(Protocol):
    @classmethod
    def from_model(cls, model: Any) -> Self: ...
