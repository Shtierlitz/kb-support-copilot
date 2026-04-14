from dataclasses import asdict, is_dataclass
from typing import Any, Generic, TypeVar

from sqlalchemy.orm import Session

from app.core.exceptions import ObjectNotFound
from app.infrastructure.db.base import Base
from app.infrastructure.db.repositories.protocols import SafeDataProtocol, SafeModelMapperProtocol

ModelType = TypeVar('ModelType', bound=Base)
ReadType = TypeVar('ReadType', bound=SafeModelMapperProtocol)


class BaseRepository(Generic[ModelType, ReadType]):
    model: type[ModelType]
    dataclass: type[ReadType]
    not_found_exception: type[Exception] = ObjectNotFound

    def __init__(self, session: Session) -> None:
        self.session = session

    def _to_payload(
        self,
        data: SafeDataProtocol,
        *,
        exclude: tuple[str, ...] = ('id',),
    ) -> dict[str, Any]:
        if not is_dataclass(data):
            raise TypeError('Repository write methods expect a dataclass payload.')

        payload = asdict(data)
        for field_name in exclude:
            payload.pop(field_name, None)
        return payload

    def __get_queryset(self, obj_id: int) -> ModelType:
        obj = self.session.get(self.model, obj_id)
        if obj is None:
            raise self.not_found_exception()
        return obj

    def get(self, obj_id: int) -> ReadType:
        obj = self.__get_queryset(obj_id)
        return self.dataclass.from_model(obj)

    def get_all(self) -> list[ReadType]:
        objects = self.session.query(self.model).all()
        return [self.dataclass.from_model(obj) for obj in objects]

    def create(self, data: SafeDataProtocol) -> int:
        obj = self.model(**self._to_payload(data))
        self.session.add(obj)
        self.session.commit()
        self.session.refresh(obj)
        return obj.id

    def update(self, obj_id: int, data: SafeDataProtocol) -> int:
        obj = self.__get_queryset(obj_id)
        payload = self._to_payload(data)

        for field_name, value in payload.items():
            setattr(obj, field_name, value)

        self.session.add(obj)
        self.session.commit()
        self.session.refresh(obj)
        return obj.id

    def delete(self, obj_id: int) -> None:
        obj = self.__get_queryset(obj_id)
        self.session.delete(obj)
        self.session.commit()
