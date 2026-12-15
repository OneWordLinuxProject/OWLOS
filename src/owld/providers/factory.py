"""Factory selecting the active AIProvider from OwlConfig."""

from __future__ import annotations

from owl_common.config import ProviderConfig
from owld.providers.base import AIProvider
from owld.providers.byok import BYOKProvider, SubscriptionProvider
from owld.providers.local import LocalProvider
from owld.providers.mock import MockProvider
from owld.providers.owlai import OWLAIProvider


def build_provider(cfg: ProviderConfig) -> AIProvider:
    kind = cfg.kind.lower().strip()
    if kind == "local":
        return LocalProvider(cfg)
    if kind == "byok":
        return BYOKProvider(cfg)
    if kind == "subscription":
        return SubscriptionProvider(cfg)
    if kind == "owlai":
        return OWLAIProvider(cfg)
    return MockProvider()
