from src.services.assistant_strategies import (
    ResponseStrategy,
    StrategyContext
)


class FirstStrategy(ResponseStrategy):
    def execute(self, request):
        return f"First: {request}"


class SecondStrategy(ResponseStrategy):
    def execute(self, request):
        return f"Second: {request}"


def test_strategy_execution():
    context = StrategyContext(FirstStrategy())

    assert context.execute("Hello") == "First: Hello"


def test_strategy_can_be_changed():
    context = StrategyContext(FirstStrategy())

    context.set_strategy(SecondStrategy())

    assert context.execute("Hello") == "Second: Hello"


def test_different_contexts_use_different_strategies():
    first = StrategyContext(FirstStrategy())
    second = StrategyContext(SecondStrategy())

    assert first.execute("Test") == "First: Test"
    assert second.execute("Test") == "Second: Test"