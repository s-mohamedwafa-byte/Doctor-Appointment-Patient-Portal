from abc import ABC, abstractmethod


class ResponseStrategy(ABC):
    """Generic interface for interchangeable response strategies."""

    @abstractmethod
    def execute(self, request):
        pass


class StrategyContext:
    """Executes whichever strategy is provided."""

    def __init__(self, strategy: ResponseStrategy):
        self.strategy = strategy

    def set_strategy(self, strategy: ResponseStrategy):
        self.strategy = strategy

    def execute(self, request):
        return self.strategy.execute(request)