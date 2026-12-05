from typing import Generic, TypeVar
from abc import ABC, abstractmethod

THarmoniseInput = TypeVar("THarmoniseInput")
THarmoniseOutput = TypeVar("THarmoniseOutput")


class HarmoniseBase(ABC, Generic[
    THarmoniseInput, THarmoniseOutput
]):
    """Abstract contract of a harmonisation step, which turns the raw files of one
    source into rows of the twin database. Implementations read the files saved by the
    collectors, convert the source fields and geometries to the common model and write
    them through HarmoniseWriter, so a step can be run again without duplicates."""

    @abstractmethod
    def harmonise(self, input: THarmoniseInput) -> THarmoniseOutput:
        raise NotImplementedError("Must be implemented")
