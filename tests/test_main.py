import pytest

from main import parse_research_response, ResearchResponse


class _FakeParser:
    def parse(self, raw_output: str) -> ResearchResponse:
        # Minimal parser stub to keep tests offline and deterministic.
        assert isinstance(raw_output, str)
        return ResearchResponse(topic="t", summary="s", sources=["a"], tools_used=["search"])


def test_parse_research_response_delegates_to_parser():
    parser = _FakeParser()
    result = parse_research_response(parser, '{"topic":"t","summary":"s"}')
    assert isinstance(result, ResearchResponse)
    assert result.topic == "t"


def test_research_response_defaults():
    r = ResearchResponse(topic="x", summary="y")
    assert r.sources == []
    assert r.tools_used == []

