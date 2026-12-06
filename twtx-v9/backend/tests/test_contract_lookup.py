"""Live adapter contract lookup follows the 1.7 Contract V2 API (no network, fake api)."""
from types import SimpleNamespace

from twtx.feeds.shioaji_feed import ShioajiFeed


class FakeContracts:
    def __init__(self, known):
        self.known = known

    def get(self, code):
        return self.known.get(code)


def _feed(raw):
    f = ShioajiFeed.__new__(ShioajiFeed)
    f.api = SimpleNamespace(_api=raw)
    return f


def test_index_uses_ix0001_not_legacy_001():
    raw = SimpleNamespace(contracts=FakeContracts({"IX0001": "TAIEX", "001": "WRONG"}), Contracts=None)
    assert _feed(raw)._resolve_index() == "TAIEX"


def test_future_prefers_contract_v2():
    raw = SimpleNamespace(contracts=FakeContracts({"TXFR1": "txf-v2"}), Contracts=None)
    assert _feed(raw)._resolve_future("TXF", "TXFR1") == "txf-v2"


def test_future_falls_back_to_legacy_facade():
    raw = SimpleNamespace(contracts=None, Contracts=SimpleNamespace(Futures={"MXFR1": "mxf-legacy"}))
    assert _feed(raw)._resolve_future("MXF", "MXFR1") == "mxf-legacy"


def test_missing_index_returns_none():
    raw = SimpleNamespace(contracts=FakeContracts({}), Contracts=None)
    assert _feed(raw)._resolve_index() is None
