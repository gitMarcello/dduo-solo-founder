from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal

import pytest

from dduo_solo_founder.pricing import (
    API_PRICING_VERSION,
    DECEMBER_API_PRICING_VERSION,
    LATE_SEPTEMBER_API_PRICING_VERSION,
    MODEL_PRICES,
    NOVEMBER_API_PRICING_VERSION,
    OCTOBER_API_PRICING_VERSION,
    api_equivalent_cost,
    embedding_price,
    resolve_model_price,
)


def test_openai_cached_tokens_are_subsets_and_reasoning_is_not_double_charged():
    result = api_equivalent_cost(
        provider="codex",
        model="gpt-5.6-terra",
        input_tokens=200_000,
        cached_input_tokens=40_000,
        cache_write_input_tokens=20_000,
        output_tokens=10_000,
        reasoning_tokens=8_000,
    )
    assert result is not None
    # 140k base input + 40k cache read + 20k cache write + 10k output.
    assert result.cost_usd == Decimal("0.458")
    assert result.uncached_input_cost_usd == Decimal("0.28")
    assert result.cached_input_cost_usd == Decimal("0.008")
    assert result.cache_write_input_cost_usd == Decimal("0.05")
    assert result.output_cost_usd == Decimal("0.12")
    assert result.numeric_details() == {
        "uncached_input_cost_pico_usd": 280_000_000_000,
        "cached_input_cost_pico_usd": 8_000_000_000,
        "cache_write_input_cost_pico_usd": 50_000_000_000,
        "output_cost_pico_usd": 120_000_000_000,
    }
    assert result.unit_price_usd_per_million is None
    assert result.pricing_version == API_PRICING_VERSION
    assert result.canonical_provider == "openai"
    assert result.canonical_model == "gpt-5.6-terra"


def test_anthropic_input_cache_classes_are_distinct():
    result = api_equivalent_cost(
        provider="claude",
        model="claude-sonnet-4-6",
        input_tokens=100_000,
        cached_input_tokens=100_000,
        cache_write_input_tokens=100_000,
        output_tokens=100_000,
        reasoning_tokens=50_000,
        cache_write_ttl="5m",
    )
    assert result is not None
    assert result.cost_usd == Decimal("2.205")
    assert result.canonical_provider == "anthropic"

    one_hour = api_equivalent_cost(
        provider="claude",
        model="claude-sonnet-4-6",
        input_tokens=100_000,
        cached_input_tokens=100_000,
        cache_write_input_tokens=100_000,
        output_tokens=100_000,
        reasoning_tokens=50_000,
        cache_write_ttl="1h",
    )
    assert one_hour is not None
    assert one_hour.cost_usd == Decimal("2.43")


def test_missing_billable_classes_and_unknown_claude_cache_ttl_are_unavailable():
    assert (
        api_equivalent_cost(
            provider="codex",
            model="gpt-5.6-terra",
            input_tokens=100,
            cached_input_tokens=0,
            output_tokens=10,
        )
        is None
    )
    assert (
        api_equivalent_cost(
            provider="claude",
            model="claude-sonnet-4-6",
            input_tokens=100,
            cached_input_tokens=0,
            cache_write_input_tokens=1,
            output_tokens=10,
            cache_write_ttl="invalid",  # type: ignore[arg-type]
        )
        is None
    )
    assert (
        api_equivalent_cost(
            provider="claude",
            model="claude-sonnet-4-6",
            input_tokens=100,
            cached_input_tokens=0,
            cache_write_input_tokens=1,
            output_tokens=10,
        )
        is None
    )


def test_exact_model_catalog_uses_only_explicit_aliases_and_is_immutable():
    alias = resolve_model_price("openai", "gpt-5.6")
    assert alias is resolve_model_price("codex", "gpt-5.6-sol")
    haiku_alias = resolve_model_price("anthropic", "claude-haiku-4-5")
    assert haiku_alias is resolve_model_price("claude", "claude-haiku-4-5-20251001")
    sonnet_alias = resolve_model_price("anthropic", "claude-sonnet-4-5")
    assert sonnet_alias is resolve_model_price("claude", "claude-sonnet-4-5-20250929")
    assert resolve_model_price("claude", "claude-sonnet") is None
    assert resolve_model_price("claude", "Claude-Sonnet-4-6") is None
    assert resolve_model_price("unknown", "gpt-5.6-terra") is None
    assert resolve_model_price(None, "gpt-5.6-terra") is None
    assert resolve_model_price("codex", None) is None
    with pytest.raises(TypeError):
        MODEL_PRICES[("openai", "invented")] = alias  # type: ignore[index]


def test_inconsistent_or_unknown_usage_is_not_priced():
    assert (
        api_equivalent_cost(
            provider="codex",
            model="unknown",
            input_tokens=100,
            cached_input_tokens=0,
            cache_write_input_tokens=0,
            output_tokens=10,
        )
        is None
    )
    assert (
        api_equivalent_cost(
            provider="codex",
            model="gpt-5.6-terra",
            input_tokens=100,
            cached_input_tokens=101,
            cache_write_input_tokens=0,
            output_tokens=0,
        )
        is None
    )
    assert (
        api_equivalent_cost(
            provider="claude",
            model="claude-sonnet-4-6",
            input_tokens=100,
            cached_input_tokens=0,
            cache_write_input_tokens=0,
            output_tokens=5,
            reasoning_tokens=6,
        )
        is None
    )
    assert (
        api_equivalent_cost(
            provider="claude",
            model="claude-sonnet-4-6",
            input_tokens=-1,
            cached_input_tokens=0,
            cache_write_input_tokens=0,
            output_tokens=0,
        )
        is None
    )


def test_zero_usage_is_a_measured_zero_and_single_rate_is_exposed():
    zero = api_equivalent_cost(
        provider="codex",
        model="gpt-5.6-luna",
        input_tokens=0,
        cached_input_tokens=0,
        cache_write_input_tokens=0,
        output_tokens=0,
    )
    assert zero is not None and zero.cost_usd == Decimal(0)
    assert zero.unit_price_usd_per_million is None

    output_only = api_equivalent_cost(
        provider="codex",
        model="gpt-5.6-luna",
        input_tokens=0,
        cached_input_tokens=0,
        cache_write_input_tokens=0,
        output_tokens=1,
    )
    assert output_only is not None
    assert output_only.cost_usd == Decimal("0.0000012")
    assert output_only.unit_price_usd_per_million == Decimal("1.20")


def test_openai_long_context_prices_the_full_request_at_official_multipliers():
    at_threshold = api_equivalent_cost(
        provider="codex",
        model="gpt-5.6-terra",
        input_tokens=272_000,
        cached_input_tokens=0,
        cache_write_input_tokens=0,
        output_tokens=10_000,
    )
    above_threshold = api_equivalent_cost(
        provider="codex",
        model="gpt-5.6-terra",
        input_tokens=300_000,
        cached_input_tokens=60_000,
        cache_write_input_tokens=30_000,
        output_tokens=10_000,
        reasoning_tokens=5_000,
    )
    assert at_threshold is not None
    assert at_threshold.cost_usd == Decimal("0.664")
    assert above_threshold is not None
    # 210k base, 60k read and 30k write all receive the 2x input
    # multiplier; output receives 1.5x. Reasoning stays within output.
    assert above_threshold.cost_usd == Decimal("1.194")
    assert above_threshold.pricing_version == API_PRICING_VERSION


def test_catalog_rejects_usage_beyond_the_model_context_window():
    openai_limit = api_equivalent_cost(
        provider="codex",
        model="gpt-5.6-terra",
        input_tokens=1_000_000,
        cached_input_tokens=0,
        cache_write_input_tokens=0,
        output_tokens=50_000,
    )
    assert openai_limit is not None
    assert (
        api_equivalent_cost(
            provider="codex",
            model="gpt-5.6-terra",
            input_tokens=1_000_000,
            cached_input_tokens=0,
            cache_write_input_tokens=0,
            output_tokens=50_001,
        )
        is None
    )

    # Current 1M Claude models keep standard rates throughout their window.
    current_long_context = api_equivalent_cost(
        provider="claude",
        model="claude-sonnet-4-6",
        input_tokens=900_000,
        cached_input_tokens=0,
        cache_write_input_tokens=0,
        output_tokens=0,
    )
    assert current_long_context is not None
    assert current_long_context.cost_usd == Decimal("2.7")

    # Legacy 4.5 and Haiku 4.5 expose a 200k window, not a premium tier.
    assert (
        api_equivalent_cost(
            provider="claude",
            model="claude-sonnet-4-5-20250929",
            input_tokens=200_001,
            cached_input_tokens=0,
            cache_write_input_tokens=0,
            output_tokens=0,
        )
        is None
    )


def test_sonnet_5_cancelled_price_increase_keeps_one_immutable_snapshot():
    before = api_equivalent_cost(
        provider="claude",
        model="claude-sonnet-5",
        input_tokens=1_000,
        cached_input_tokens=0,
        cache_write_input_tokens=0,
        output_tokens=100,
        occurred_at=datetime(2026, 8, 31, 23, 59, 59, tzinfo=timezone.utc),
    )
    after = api_equivalent_cost(
        provider="claude",
        model="claude-sonnet-5",
        input_tokens=1_000,
        cached_input_tokens=0,
        cache_write_input_tokens=0,
        output_tokens=100,
        occurred_at=datetime(2026, 9, 1, tzinfo=timezone.utc),
    )
    assert before is not None and before.cost_usd == Decimal("0.003")
    assert after is not None and after.cost_usd == Decimal("0.003")
    assert before.pricing_version == API_PRICING_VERSION
    assert after.pricing_version == API_PRICING_VERSION


def test_embedding_snapshot_remains_backward_compatible():
    assert embedding_price("text-embedding-3-large", 1_000_000) == (
        Decimal("0.13"),
        Decimal("0.13"),
        "openai-text-embedding-3-large-2026-08",
    )
    assert embedding_price("text-embedding-3-small", 1_000_000) == (None, None, None)
    assert embedding_price("text-embedding-3-large", -1) == (None, None, None)


def test_september_models_have_separate_prices_and_keep_legacy_snapshot():
    from dduo_solo_founder.pricing import SEPTEMBER_API_PRICING_VERSION

    astra = api_equivalent_cost(
        provider="codex", model="gpt-6-astra", input_tokens=100_000,
        cached_input_tokens=50_000, cache_write_input_tokens=20_000,
        output_tokens=10_000,
    )
    assert astra is not None
    assert astra.cost_usd == Decimal("1.10")
    assert astra.pricing_version == SEPTEMBER_API_PRICING_VERSION
    assert astra.cached_input_cost_usd == Decimal("0.05")
    fable = api_equivalent_cost(
        provider="claude", model="claude-fable-5-1", input_tokens=30_000,
        cached_input_tokens=50_000, cache_write_input_tokens=20_000,
        output_tokens=10_000, cache_write_ttl="5m",
    )
    assert fable is not None and fable.cost_usd == Decimal("1.0625")
    assert fable.pricing_version == SEPTEMBER_API_PRICING_VERSION
    one_hour = api_equivalent_cost(
        provider="claude", model="claude-fable-5-1", input_tokens=30_000,
        cached_input_tokens=50_000, cache_write_input_tokens=20_000,
        output_tokens=10_000, cache_write_ttl="1h",
    )
    assert one_hour is not None and one_hour.cost_usd == Decimal("1.2125")
    assert resolve_model_price("claude", "claude-fable-5").pricing_version == API_PRICING_VERSION
    assert resolve_model_price("codex", "gpt-5.6-terra").pricing_version == API_PRICING_VERSION
    assert resolve_model_price("codex", "gpt-6-astra-future") is None


def test_astra_long_context_prices_the_whole_request_without_double_counting():
    base = dict(provider="openai", model="gpt-6-astra", cached_input_tokens=100_000,
                cache_write_input_tokens=20_000, output_tokens=10_000)
    short = api_equivalent_cost(input_tokens=272_000, **base)
    long = api_equivalent_cost(input_tokens=272_001, **base)
    assert short is not None and short.cost_usd == Decimal("2.37")
    assert long is not None and long.cost_usd == Decimal("4.49002")
    assert long.output_cost_usd == Decimal("0.75")
    assert long.cached_input_cost_usd == Decimal("0.20")


@pytest.mark.parametrize(
    ("model", "rates", "short_cost", "long_cost", "version"),
    [
        (
            "gpt-6.3-astra",
            ("8", "0.40", "10", "40"),
            "1.856",
            "3.512016",
            DECEMBER_API_PRICING_VERSION,
        ),
        (
            "gpt-6.2-astra",
            ("8", "0.40", "10", "40"),
            "1.856",
            "3.512016",
            NOVEMBER_API_PRICING_VERSION,
        ),
        (
            "gpt-6.2-sol",
            ("2", "0.10", "2.50", "10"),
            "0.464",
            "0.878004",
            NOVEMBER_API_PRICING_VERSION,
        ),
        (
            "gpt-6.1-terra",
            ("1", "0.05", "1.25", "5"),
            "0.232",
            "0.439002",
            NOVEMBER_API_PRICING_VERSION,
        ),
        (
            "gpt-6.1-sol",
            ("2", "0.10", "2.50", "10"),
            "0.464",
            "0.878004",
            OCTOBER_API_PRICING_VERSION,
        ),
        (
            "gpt-6-sol",
            ("2", "0.20", "2.50", "10"),
            "0.474",
            "0.898004",
            LATE_SEPTEMBER_API_PRICING_VERSION,
        ),
        (
            "gpt-6-luna",
            ("0.10", "0.01", "0.125", "0.50"),
            "0.0237",
            "0.0449002",
            LATE_SEPTEMBER_API_PRICING_VERSION,
        ),
    ],
)
def test_new_openai_models_use_exact_snapshot_and_long_context_rates(
    model, rates, short_cost, long_cost, version
):
    price = resolve_model_price("codex", model)
    assert price is not None
    assert (
        price.input_usd_per_million,
        price.cached_input_usd_per_million,
        price.cache_write_input_usd_per_million,
        price.output_usd_per_million,
    ) == tuple(Decimal(rate) for rate in rates)
    assert price.context_window_tokens == 1_050_000
    assert price.max_output_tokens == 128_000
    assert price.pricing_version == version

    usage = dict(provider="codex", model=model, cached_input_tokens=100_000,
                 cache_write_input_tokens=20_000, output_tokens=10_000)
    short = api_equivalent_cost(input_tokens=272_000, **usage)
    long = api_equivalent_cost(input_tokens=272_001, **usage)
    assert short is not None and short.cost_usd == Decimal(short_cost)
    assert long is not None and long.cost_usd == Decimal(long_cost)
    assert long.pricing_version == version
    assert long.canonical_provider == "openai"
    assert long.canonical_model == model

    output_only = dict(provider="codex", model=model, input_tokens=0,
                       cached_input_tokens=0, cache_write_input_tokens=0)
    at_output_limit = api_equivalent_cost(output_tokens=128_000, **output_only)
    above_output_limit = api_equivalent_cost(output_tokens=128_001, **output_only)
    assert at_output_limit is not None
    assert at_output_limit.cost_usd == Decimal(rates[3]) * Decimal("0.128")
    assert above_output_limit is None


def test_new_model_entries_do_not_reprice_older_models_or_guess_suffixes():
    assert resolve_model_price("codex", "gpt-5.6-sol").pricing_version == API_PRICING_VERSION
    assert resolve_model_price("codex", "gpt-5.6-luna").pricing_version == API_PRICING_VERSION
    assert resolve_model_price("codex", "gpt-6-sol-future") is None
    assert resolve_model_price("codex", "gpt-6-luna-future") is None
    assert resolve_model_price("codex", "gpt-6-sol").pricing_version == (
        LATE_SEPTEMBER_API_PRICING_VERSION
    )
    assert resolve_model_price("claude", "claude-opus-5").pricing_version == API_PRICING_VERSION
    assert resolve_model_price("claude", "claude-sonnet-5").pricing_version == API_PRICING_VERSION
    for provider, model in [("codex", "gpt-6.1-sol"), ("claude", "claude-opus-5-5"),
                            ("claude", "claude-sonnet-5-5"), ("claude", "claude-haiku-5-5")]:
        assert resolve_model_price(provider, f"{model}-future") is None
    assert resolve_model_price("codex", "gpt-6.1") is None
    assert resolve_model_price("codex", "gpt-6.2") is None
    assert resolve_model_price("codex", "gpt-6.2-terra") is None
    for model in ("gpt-6.2-astra", "gpt-6.2-sol", "gpt-6.1-terra"):
        assert resolve_model_price("codex", model).pricing_version == NOVEMBER_API_PRICING_VERSION
        assert resolve_model_price("codex", f"{model}-future") is None
    assert resolve_model_price("codex", "gpt-6.1-sol").pricing_version == OCTOBER_API_PRICING_VERSION


@pytest.mark.parametrize("model,cost", [
    ("gpt-6.3-astra", "22.432"),
    ("gpt-6.2-astra", "22.432"),
    ("gpt-6.2-sol", "5.608"),
    ("gpt-6.1-terra", "2.804"),
])
def test_modern_openai_models_enforce_the_exact_input_and_output_limits(model, cost):
    usage = dict(provider="codex", model=model, cached_input_tokens=0, cache_write_input_tokens=0)
    at_limit = api_equivalent_cost(**usage, input_tokens=922_000, output_tokens=128_000)
    assert at_limit is not None and at_limit.cost_usd == Decimal(cost)
    assert api_equivalent_cost(**usage, input_tokens=922_001, output_tokens=0) is None
    assert api_equivalent_cost(**usage, input_tokens=0, output_tokens=128_001) is None
    # Cache hits are still input, and cannot hide an impossible prompt size.
    assert api_equivalent_cost(
        **{**usage, "cached_input_tokens": 922_001}, input_tokens=922_001, output_tokens=0,
    ) is None


@pytest.mark.parametrize(
    ("model", "short_cost", "one_hour_cost", "output_rate"),
    [
        ("claude-fable-5-2", "0.85", "0.97", "40"),
        ("claude-mythos-5-2", "0.85", "0.97", "40"),
        ("claude-mythos-5-1", "1.0625", "1.2125", "50"),
        ("claude-mythos-5", "1.10", "1.25", "50"),
        ("claude-opus-5-6", "0.43", "0.49", "20"),
        ("claude-sonnet-5-6", "0.215", "0.245", "10"),
        ("claude-opus-5-5", "0.43", "0.49", "20"),
        ("claude-sonnet-5-5", "0.215", "0.245", "10"),
        ("claude-haiku-5-5", "0.011", "0.0125", "0.50"),
    ],
)
def test_claude_prices_cache_classes_and_enforces_request_limits(
    model, short_cost, one_hour_cost, output_rate
):
    usage = dict(provider="claude", model=model, input_tokens=30_000,
                 cached_input_tokens=50_000, cache_write_input_tokens=20_000,
                 output_tokens=10_000, reasoning_tokens=5_000)
    short = api_equivalent_cost(**usage, cache_write_ttl="5m")
    one_hour = api_equivalent_cost(**usage, cache_write_ttl="1h")
    assert short is not None and short.cost_usd == Decimal(short_cost)
    assert one_hour is not None and one_hour.cost_usd == Decimal(one_hour_cost)
    version = OCTOBER_API_PRICING_VERSION if model.endswith("-5-5") else DECEMBER_API_PRICING_VERSION
    assert short.pricing_version == one_hour.pricing_version == version
    assert resolve_model_price("claude", f"{model}-future") is None
    assert short.canonical_model == model and short.canonical_provider == "anthropic"
    assert api_equivalent_cost(**usage) is None  # Unknown cache retention is not a free write.

    output_only = dict(provider="claude", model=model, input_tokens=0,
                       cached_input_tokens=0, cache_write_input_tokens=0)
    at_limit = api_equivalent_cost(**output_only, output_tokens=128_000)
    assert at_limit is not None and at_limit.cost_usd == Decimal(output_rate) * Decimal("0.128")
    assert api_equivalent_cost(**output_only, output_tokens=128_001) is None
    assert api_equivalent_cost(**{**usage, "input_tokens": 1_000_000}, cache_write_ttl="5m") is None


@pytest.mark.parametrize(
    ("extra_class", "ttl", "expected"),
    [
        ("input_tokens", "5m", "0.0550005"),
        ("cached_input_tokens", "5m", "0.05500005"),
        ("cache_write_input_tokens", "5m", "0.055000625"),
        ("input_tokens", "1h", "0.0625005"),
        ("cached_input_tokens", "1h", "0.06250005"),
        ("cache_write_input_tokens", "1h", "0.062501"),
    ],
)
def test_haiku_55_threshold_counts_all_input_classes_but_not_output(extra_class, ttl, expected):
    usage = dict(provider="claude", model="claude-haiku-5-5", input_tokens=30_000,
                 cached_input_tokens=50_000, cache_write_input_tokens=20_000,
                 output_tokens=10_000, cache_write_ttl=ttl)
    short = api_equivalent_cost(**usage)
    assert short is not None
    assert short.cost_usd == Decimal("0.011" if ttl == "5m" else "0.0125")
    usage[extra_class] += 1
    long = api_equivalent_cost(**usage)
    assert long is not None and long.cost_usd == Decimal(expected)
    assert long.output_cost_usd == Decimal("0.025")
