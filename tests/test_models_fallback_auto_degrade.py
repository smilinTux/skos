"""An unknown role falling back to a ``sk-auto`` default must still auto-degrade."""
from __future__ import annotations

import warnings

from skos.models import Registry

REG = {
    "backends": {"real": {"url": "http://gw/v1", "model": "real-model"}},
    "roles": {"sk-default": "real", "sk-auto": "auto"},
    "defaults": {"role": "sk-auto"},
}


def test_unknown_role_with_sk_auto_default_degrades_to_sk_default():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        b = Registry(REG).resolve(role="sk-removed")
    assert b.name == "real"
    assert b.model == "real-model"


def test_unknown_role_still_warns(capsys):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        Registry(REG).resolve(role="sk-removed")
    assert any("unresolved target 'sk-removed'" in str(x.message) for x in w)
    assert "maps to no backend" not in capsys.readouterr().err


def test_sk_auto_default_without_sk_default_returns_empty_backend(capsys):
    reg = {"backends": {}, "roles": {"sk-auto": "auto"}, "defaults": {"role": "sk-auto"}}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        b = Registry(reg).resolve(role="sk-removed")
    assert not b.model
    assert "maps to no backend" in capsys.readouterr().err


def test_concrete_default_role_unchanged():
    reg = {"backends": {"real": {"model": "m"}}, "roles": {"sk-default": "real"}}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        assert Registry(reg).resolve(role="nope").name == "real"
