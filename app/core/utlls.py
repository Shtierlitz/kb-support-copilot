from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable
from contextlib import contextmanager
from functools import wraps
from typing import Any, TypeVar

from sqlalchemy import event
from sqlalchemy.orm import object_session

T = TypeVar('T', bound='SafeModelMapper')


class UnsafeModelMappingError(RuntimeError):
    """Raised when model-to-dataclass mapping triggers an implicit database load."""


class SafeModelMapper(ABC):
    """
    Base class for read-side dataclasses mapped from ORM models.

    Contract:
    - repositories preload all data needed for mapping
    - from_model() must only read already loaded attributes
    - any implicit SQLAlchemy lazy load during mapping raises an error
    """

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)

        raw_from_model = cls.__dict__.get('from_model')
        if raw_from_model is None:
            return

        function = raw_from_model.__func__ if isinstance(raw_from_model, classmethod) else raw_from_model
        if getattr(function, '_safe_model_mapper_wrapped', False):
            return

        @wraps(function)
        def guarded(inner_cls: type[T], model: Any) -> T:
            with inner_cls._mapping_guard(model):
                return function(inner_cls, model)

        guarded._safe_model_mapper_wrapped = True
        setattr(cls, 'from_model', classmethod(guarded))

    @classmethod
    @abstractmethod
    def from_model(cls: type[T], model: Any) -> T:
        """Build a dataclass from a preloaded ORM model."""

    @classmethod
    def from_models(cls: type[T], models: Iterable[Any]) -> list[T]:
        return [cls.from_model(model) for model in models]

    @classmethod
    @contextmanager
    def _mapping_guard(cls, model: Any):
        session = object_session(model)
        if session is None:
            yield
            return

        def prevent_implicit_load(orm_execute_state: Any) -> None:
            if orm_execute_state.is_relationship_load or orm_execute_state.is_column_load:
                raise UnsafeModelMappingError(
                    f'{cls.__name__}.from_model() triggered an implicit SQLAlchemy load. '
                    'Preload required relationships/columns in the repository before mapping.'
                )

        event.listen(session, 'do_orm_execute', prevent_implicit_load)
        try:
            yield
        finally:
            event.remove(session, 'do_orm_execute', prevent_implicit_load)
