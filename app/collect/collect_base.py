from abc import ABC, abstractmethod
from typing import Generic, TypeVar

TCollectInput = TypeVar("TCollectInput")
TCollectOutput = TypeVar("TCollectOutput")


class CollectBase(ABC, Generic[
    TCollectInput, TCollectOutput
]):
    """Common contract for every collector of an external data source. It is generic
    over the input type with the options of one poll and the output type with its
    result, and each concrete collector such as CollectToplo reads one source and keeps
    its raw data for the later harmonisation."""

    @abstractmethod
    def collect(self, input: TCollectInput) -> TCollectOutput:
        raise NotImplementedError("Must be implemented")
