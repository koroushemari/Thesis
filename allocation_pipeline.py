from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from statistics import NormalDist
from typing import Dict, Iterable, List, Sequence
from zipfile import ZipFile
import xml.etree.ElementTree as ET

import numpy as np


XML_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
SCENARIO_ORDER = ("DAPS", "DiRe", "HWTP", "SWUC")
SCENARIO_STRESS_PARAMS = {
    "DAPS": {
        "tail_base": 0.55,
        "tail_scale": 0.75,
        "epl_base": 0.020,
        "epl_cap": 0.100,
        "theta_boost": 0.65,
        "regime_threshold": 1.65,
        "jump_scale": 0.55,
        "lgd_jump_scale": 0.20,
    },
    "DiRe": {
        "tail_base": 0.70,
        "tail_scale": 0.95,
        "epl_base": 0.028,
        "epl_cap": 0.130,
        "theta_boost": 0.90,
        "regime_threshold": 1.55,
        "jump_scale": 0.72,
        "lgd_jump_scale": 0.26,
    },
    "HWTP": {
        "tail_base": 0.25,
        "tail_scale": 0.55,
        "epl_base": 0.010,
        "epl_cap": 0.070,
        "theta_boost": 0.35,
        "regime_threshold": 1.85,
        "jump_scale": 0.28,
        "lgd_jump_scale": 0.12,
    },
    "SWUC": {
        "tail_base": 0.85,
        "tail_scale": 1.15,
        "epl_base": 0.024,
        "epl_cap": 0.150,
        "theta_boost": 1.10,
        "regime_threshold": 1.25,
        "jump_scale": 1.10,
        "lgd_jump_scale": 0.38,
    },
}


DEFAULT_CONFIG = {
    "n_obligors": 5000,
    "maturity_years": 5.0,
    "analysis_year": "2027",
    "reference_lambda": 0.03,
    "risk_free_rate": 0.02,
    "average_production": 1.0,
    "diversification_cap": 0.02,
    "capital_budget": 100.0,
    "p0": 0.0,
    "alpha": np.array([0.0, 0.0, 0.0], dtype=float),
    "beta": np.array([0.1, 0.5, 0.8], dtype=float),
    "climate_weights": np.array([1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0], dtype=float),
    "quadrature_upper": 30.0,
    "quadrature_points": 192,
    "monte_carlo_draws": 1_000_000,
    "monte_carlo_chunk_size": 5_000,
    "north_america_regions": ("Canada - CAN", "Mexico - MEX"),
    "region_scope": "global",
    "seed": 20260313,
    "eta_spread": 0.05,
    "eta_quantiles": (0.05, 0.95),
    "pd_method": "analytic_gaussian",
    "allocation_method": "capped_softmax",
    "allocation_temperature": 0.75,
    "allocation_floor_mix": 0.005,
    "loss_distribution_draws": 25_000,
    "loss_distribution_chunk_size": 1_000,
    "loss_given_default": 0.45,
    "store_loss_distribution_rows": True,
    "store_obligor_rows": True,
    "sensitivity_rate_grid": [0.0, 0.01, 0.02, 0.03, 0.04, 0.05],
    "sensitivity_loss_distribution_draws": 5_000,
    "tail_quantile": 0.90,
    "hazard_tail_blend": 0.60,
    "region_tail_blend": 0.35,
    "pd_tail_scale": 0.22,
    "regime_power": 1.35,
}


def _column_index_from_ref(ref: str) -> int:
    letters = []
    for ch in ref:
        if ch.isalpha():
            letters.append(ch)
        else:
            break
    index = 0
    for ch in letters:
        index = index * 26 + (ord(ch.upper()) - ord("A") + 1)
    return max(index - 1, 0)


def _load_shared_strings(zf: ZipFile) -> List[str]:
    try:
        root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
    except KeyError:
        return []

    values: List[str] = []
    for si in root.findall(f"{{{XML_NS}}}si"):
        text_parts = [node.text or "" for node in si.iter(f"{{{XML_NS}}}t")]
        values.append("".join(text_parts))
    return values


def _cell_value(cell: ET.Element, shared_strings: Sequence[str]) -> str:
    cell_type = cell.attrib.get("t")
    if cell_type == "s":
        value = cell.find(f"{{{XML_NS}}}v")
        if value is None or value.text is None:
            return ""
        return shared_strings[int(value.text)]
    if cell_type == "inlineStr":
        return "".join(node.text or "" for node in cell.iter(f"{{{XML_NS}}}t"))
    value = cell.find(f"{{{XML_NS}}}v")
    return "" if value is None or value.text is None else value.text


def iter_xlsx_rows(path: Path) -> Iterable[List[str]]:
    with ZipFile(path) as zf:
        shared_strings = _load_shared_strings(zf)
        with zf.open("xl/worksheets/sheet1.xml") as sheet_handle:
            for _, elem in ET.iterparse(sheet_handle, events=("end",)):
                if elem.tag != f"{{{XML_NS}}}row":
                    continue

                row_values: List[str] = []
                current_index = 0
                for cell in elem.findall(f"{{{XML_NS}}}c"):
                    target_index = _column_index_from_ref(cell.attrib.get("r", "A1"))
                    while current_index < target_index:
                        row_values.append("")
                        current_index += 1
                    row_values.append(_cell_value(cell, shared_strings))
                    current_index += 1
                elem.clear()
                yield row_values


def iter_xlsx_dicts(path: Path) -> Iterable[Dict[str, str]]:
    row_iter = iter_xlsx_rows(path)
    header = next(row_iter)
    width = len(header)
    for row in row_iter:
        if len(row) < width:
            row = row + [""] * (width - len(row))
        yield dict(zip(header, row[:width]))


def normalize_sector(name: str) -> str:
    return " ".join((name or "").strip().split())


def winsorize(values: np.ndarray, lower: float = 0.05, upper: float = 0.95) -> np.ndarray:
    if values.size == 0:
        return values
    lo, hi = np.quantile(values, [lower, upper])
    return np.clip(values, lo, hi)


def rescale_eta(raw_ratio: np.ndarray, risk_free_rate: float, eta_spread: float, quantiles: Sequence[float]) -> np.ndarray:
    clipped = winsorize(np.asarray(raw_ratio, dtype=float), lower=float(quantiles[0]), upper=float(quantiles[1]))
    lo = float(np.min(clipped))
    hi = float(np.max(clipped))
    if hi - lo < 1e-12:
        normalized = np.full_like(clipped, 0.5, dtype=float)
    else:
        normalized = (clipped - lo) / (hi - lo)
    return float(risk_free_rate) + float(eta_spread) * normalized


def aggregate_mean(records: Iterable[Dict[str, object]], group_keys: Sequence[str], value_key: str) -> List[Dict[str, object]]:
    buckets: Dict[tuple, List[float]] = {}
    for record in records:
        key = tuple(record[k] for k in group_keys)
        buckets.setdefault(key, []).append(float(record[value_key]))

    aggregated: List[Dict[str, object]] = []
    for key, values in buckets.items():
        row = {group_keys[i]: key[i] for i in range(len(group_keys))}
        row[value_key] = float(sum(values) / len(values))
        aggregated.append(row)
    return aggregated


def tail_blend(values: Iterable[float], quantile: float, blend: float) -> float:
    arr = np.asarray(list(values), dtype=float)
    if arr.size == 0:
        return 0.0
    arr = arr[np.isfinite(arr)]
    if arr.size == 0:
        return 0.0
    arr = np.abs(arr)
    arr = arr[arr > 1e-12]
    if arr.size == 0:
        return 0.0
    mean_value = float(arr.mean())
    tail_value = float(np.quantile(arr, quantile))
    return (1.0 - blend) * mean_value + blend * tail_value


def normalize_positive_scores(values: Sequence[float], upper_clip: float = 2.5) -> np.ndarray:
    arr = np.asarray(values, dtype=float)
    if arr.size == 0:
        return arr
    positive = arr[arr > 1e-12]
    if positive.size == 0:
        return np.zeros_like(arr)
    center = float(np.quantile(positive, 0.5))
    tail = float(np.quantile(positive, 0.9))
    scale = max(tail - center, 1e-12)
    normalized = np.clip((arr - center) / scale, 0.0, upper_clip)
    return normalized


def prepare_direct_impacts(
    path: Path,
    raw_scenarios: str | Sequence[str],
    scenario_label: str,
    regions: Sequence[str],
    year_col: str,
    cfg: Dict[str, object],
) -> Dict[str, object]:
    if isinstance(raw_scenarios, str):
        raw_scenario_set = {raw_scenarios}
    else:
        raw_scenario_set = {str(item) for item in raw_scenarios}
    params = SCENARIO_STRESS_PARAMS[scenario_label]
    tail_quantile = float(cfg["tail_quantile"])
    region_tail_blend = float(cfg["region_tail_blend"])
    hazard_tail_blend = float(cfg["hazard_tail_blend"])

    parsed: List[Dict[str, object]] = []
    for row in iter_xlsx_dicts(path):
        if row.get("Scenario") not in raw_scenario_set:
            continue
        value = float(row.get(year_col) or 0.0)
        variable_parts = (row.get("Variable") or "").split("|")
        if len(variable_parts) < 3:
            continue
        parsed.append(
            {
                "region": row.get("Region", ""),
                "shock": variable_parts[0],
                "hazard": variable_parts[1],
                "sector": normalize_sector(variable_parts[-1]),
                "value": value,
            }
        )

    if regions:
        regional = [record for record in parsed if record["region"] in regions]
        source_scope = "north_america"
        if not regional or all(abs(float(record["value"])) < 1e-12 for record in regional):
            regional = parsed
            source_scope = "global_fallback"
    else:
        regional = parsed
        source_scope = "global"

    for record in regional:
        if record["shock"] == "labour_productivity_loss":
            record["shock"] = "productivity_loss"

    grouped: Dict[tuple[str, str, str, str], List[float]] = {}
    for record in regional:
        key = (str(record["region"]), str(record["sector"]), str(record["shock"]), str(record["hazard"]))
        grouped.setdefault(key, []).append(float(record["value"]))

    hazard_aggregates: Dict[tuple[str, str, str], List[float]] = {}
    for (region, sector, shock, _hazard), values in grouped.items():
        hazard_value = tail_blend(values, quantile=tail_quantile, blend=region_tail_blend)
        hazard_aggregates.setdefault((region, sector, shock), []).append(hazard_value)

    lookup: Dict[tuple[str, str, str], float] = {}
    entity_tail_sources: Dict[tuple[str, str], List[float]] = {}
    for (region, sector, shock), values in hazard_aggregates.items():
        aggregated_value = tail_blend(values, quantile=tail_quantile, blend=hazard_tail_blend)
        lookup[(region, sector, shock)] = aggregated_value
        entity_tail_sources.setdefault((region, sector), []).extend(values)

    entities = sorted({(region, sector) for region, sector, _shock in lookup})

    sector_rows = []
    severity_scores: List[float] = []
    hazard_scores: List[float] = []
    for region, sector in entities:
        theta_1_raw = float(lookup.get((region, sector, "productivity_loss"), 0.0))
        theta_2_raw = float(lookup.get((region, sector, "production_lost"), 0.0))
        theta_3_raw = float(lookup.get((region, sector, "capital_destruction"), 0.0))
        severity_scores.append(0.30 * theta_1_raw + 0.35 * theta_2_raw + 0.35 * theta_3_raw)
        hazard_scores.append(
            tail_blend(entity_tail_sources.get((region, sector), []), quantile=tail_quantile, blend=hazard_tail_blend)
        )
        sector_rows.append(
            {
                "scenario": scenario_label,
                "region": region,
                "sector": sector,
                "theta_1_raw": theta_1_raw,
                "theta_2_raw": theta_2_raw,
                "theta_3_raw": theta_3_raw,
                "theta_1": -(theta_1_raw / 100.0),
                "theta_2": -(theta_2_raw / 100.0),
                "theta_3": -(theta_3_raw / 100.0),
                "ngfs_pd_proxy": 0.0,
                "source_scope": source_scope,
            }
        )

    severity_norm = normalize_positive_scores(severity_scores)
    hazard_norm = normalize_positive_scores(hazard_scores)
    for idx, row in enumerate(sector_rows):
        composite = 0.6 * float(severity_norm[idx]) + 0.4 * float(hazard_norm[idx])
        tail_intensity = params["tail_base"] + params["tail_scale"] * composite
        damage_share = min(
            (0.45 * row["theta_2_raw"] + 0.55 * row["theta_3_raw"]) / 100.0,
            0.30,
        )
        epl_fraction = min(
            params["epl_cap"],
            params["epl_base"] + 0.015 * composite + 0.30 * damage_share,
        )
        lgd_stress = min(
            1.5,
            0.20 + 0.45 * composite + 0.25 * min(row["theta_3_raw"] / 2.0, 1.0),
        )
        row["tail_intensity"] = round(float(tail_intensity), 6)
        row["epl_fraction"] = round(float(epl_fraction), 6)
        row["lgd_stress"] = round(float(lgd_stress), 6)
        row["theta_scale"] = round(float(1.0 + params["theta_boost"] * composite), 6)

    return {"scenario": scenario_label, "source_scope": source_scope, "sector_rows": sector_rows}


def prepare_climacred(
    path: Path,
    raw_scenario: str,
    scenario_label: str,
    regions: Sequence[str],
    year_col: str,
    cfg: Dict[str, object],
) -> Dict[str, object]:
    keep_prefixes = {
        "corporate_bond_spread_adjustment",
        "corporate_bond_price_rel_adjustment",
        "equity_relative_adjustment",
        "baseline_pd",
        "pd_adjustment",
    }
    params = SCENARIO_STRESS_PARAMS[scenario_label]

    parsed: List[Dict[str, object]] = []
    for row in iter_xlsx_dicts(path):
        if row.get("Scenario") != raw_scenario:
            continue
        if regions and row.get("Region") not in regions:
            continue
        variable_parts = (row.get("Variable") or "").split("|")
        if len(variable_parts) < 2 or variable_parts[0] not in keep_prefixes:
            continue
        parsed.append(
            {
                "region": row.get("Region", ""),
                "shock": variable_parts[0],
                "sector": normalize_sector(variable_parts[1]),
                "value": float(row.get(year_col) or 0.0),
            }
        )

    sector_shock = aggregate_mean(parsed, ("region", "sector", "shock"), "value")
    lookup = {(row["region"], row["sector"], row["shock"]): row["value"] for row in sector_shock}
    entities = sorted({(str(row["region"]), str(row["sector"])) for row in sector_shock})

    raw_spread = np.array([float(lookup.get((region, sector, "corporate_bond_spread_adjustment"), 0.0)) for region, sector in entities])
    raw_price = np.array([float(lookup.get((region, sector, "corporate_bond_price_rel_adjustment"), 0.0)) for region, sector in entities])
    raw_equity = np.array([float(lookup.get((region, sector, "equity_relative_adjustment"), 0.0)) for region, sector in entities])
    raw_baseline_pd = np.array([float(lookup.get((region, sector, "baseline_pd"), 0.0)) for region, sector in entities])
    raw_pd_adjustment = np.array([float(lookup.get((region, sector, "pd_adjustment"), 0.0)) for region, sector in entities])

    raw_spread = winsorize(raw_spread, lower=0.02, upper=0.98)
    raw_price = winsorize(raw_price, lower=0.02, upper=0.98)
    raw_equity = winsorize(raw_equity, lower=0.02, upper=0.98)
    raw_pd_adjustment = winsorize(raw_pd_adjustment, lower=0.02, upper=0.98)

    downside_spread = np.maximum(raw_spread, 0.0)
    downside_price = np.maximum(-raw_price, 0.0)
    downside_equity = np.maximum(-raw_equity, 0.0)
    combined_pd_proxy = np.maximum(raw_baseline_pd + raw_pd_adjustment, 0.0) / 100.0

    spread_norm = normalize_positive_scores(downside_spread)
    price_norm = normalize_positive_scores(downside_price)
    equity_norm = normalize_positive_scores(downside_equity)
    pd_norm = normalize_positive_scores(combined_pd_proxy)
    composite_tail = 0.32 * spread_norm + 0.26 * price_norm + 0.24 * equity_norm + 0.18 * pd_norm

    sector_rows = []
    for i, (region, sector) in enumerate(entities):
        tail_intensity = params["tail_base"] + params["tail_scale"] * float(composite_tail[i])
        epl_fraction = min(
            params["epl_cap"],
            params["epl_base"] + 0.010 * float(composite_tail[i]) + 0.10 * float(combined_pd_proxy[i]),
        )
        lgd_stress = min(
            1.5,
            0.15 + 0.40 * float(composite_tail[i]) + 2.0 * min(float(combined_pd_proxy[i]), 0.20),
        )
        sector_rows.append(
            {
                "scenario": scenario_label,
                "region": region,
                "sector": sector,
                "theta_1_raw": float(raw_spread[i]),
                "theta_2_raw": float(raw_price[i]),
                "theta_3_raw": float(raw_equity[i]),
                "theta_1": -(float(raw_spread[i]) / 100.0),
                "theta_2": float(raw_price[i]) / 100.0,
                "theta_3": float(raw_equity[i]) / 100.0,
                "ngfs_pd_proxy": float(combined_pd_proxy[i]),
                "tail_intensity": round(float(tail_intensity), 6),
                "epl_fraction": round(float(epl_fraction), 6),
                "lgd_stress": round(float(lgd_stress), 6),
                "theta_scale": round(float(1.0 + params["theta_boost"] * float(composite_tail[i])), 6),
                "source_scope": "north_america" if regions else "global",
            }
        )

    return {"scenario": scenario_label, "source_scope": "north_america" if regions else "global", "sector_rows": sector_rows}


def build_sector_loadings(
    scenario_inputs: Dict[str, Dict[str, object]]
) -> tuple[Dict[tuple[str, str], np.ndarray], np.ndarray, List[tuple[str, str]]]:
    common_entities = None
    for payload in scenario_inputs.values():
        entities = {(str(row["region"]), str(row["sector"])) for row in payload["sector_rows"]}
        common_entities = entities if common_entities is None else common_entities.intersection(entities)
    sector_list = sorted(common_entities or set())

    feature_rows = []
    for entity in sector_list:
        row_features: List[float] = []
        for scenario_name in scenario_inputs:
            scenario_lookup = {
                (str(r["region"]), str(r["sector"])): r for r in scenario_inputs[scenario_name]["sector_rows"]
            }
            row = scenario_lookup[entity]
            row_features.extend(
                [
                    float(row["theta_1"]),
                    float(row["theta_2"]),
                    float(row["theta_3"]),
                    float(row.get("tail_intensity", 0.0)),
                    float(row.get("epl_fraction", 0.0)),
                ]
            )
        feature_rows.append(row_features)

    feature_matrix = np.array(feature_rows, dtype=float)
    centered = feature_matrix - feature_matrix.mean(axis=0, keepdims=True)
    scales = centered.std(axis=0, keepdims=True)
    scales[scales == 0] = 1.0
    scaled = centered / scales

    _, singular_values, vh = np.linalg.svd(scaled, full_matrices=False)
    scores = scaled @ vh[:2].T
    norms = np.linalg.norm(scores, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    loadings = scores / norms
    explained = singular_values[:2] ** 2
    explained = explained / explained.sum()
    eigenvalues = 3.0 * explained

    loading_map = {sector_list[i]: loadings[i] for i in range(len(sector_list))}
    return loading_map, eigenvalues, sector_list


def build_portfolio(
    sectors: Sequence[tuple[str, str]], loading_map: Dict[tuple[str, str], np.ndarray], cfg: Dict[str, object]
) -> List[Dict[str, float]]:
    rng = np.random.default_rng(int(cfg["seed"]))
    chosen_indices = rng.integers(0, len(sectors), size=int(cfg["n_obligors"]))
    a_values = rng.uniform(0.0, 0.5, size=int(cfg["n_obligors"]))
    b_values = rng.uniform(1.0, 4.0, size=int(cfg["n_obligors"]))
    sigma_values = rng.uniform(0.1, 0.5, size=int(cfg["n_obligors"]))
    rho_values = rng.uniform(-0.95, 0.95, size=int(cfg["n_obligors"]))
    raw_ratios = a_values / b_values
    eta_values = rescale_eta(
        raw_ratios,
        risk_free_rate=float(cfg["risk_free_rate"]),
        eta_spread=float(cfg["eta_spread"]),
        quantiles=cfg["eta_quantiles"],
    )
    portfolio: List[Dict[str, float]] = []
    for obligor_id, entity_index in enumerate(chosen_indices, start=1):
        region, sector = sectors[int(entity_index)]
        a = float(a_values[obligor_id - 1])
        b = float(b_values[obligor_id - 1])
        sigma = float(sigma_values[obligor_id - 1])
        rho = float(rho_values[obligor_id - 1])
        u1, u2 = loading_map[(str(region), str(sector))]
        portfolio.append(
            {
                "obligor_id": float(obligor_id),
                "region": str(region),
                "sector": str(sector),
                "p0": float(cfg["p0"]),
                "a": a,
                "b": b,
                "sigma": sigma,
                "rho": rho,
                "eta_raw_ratio": float(raw_ratios[obligor_id - 1]),
                "eta": float(eta_values[obligor_id - 1]),
                "u1": float(u1),
                "u2": float(u2),
            }
        )
    return portfolio


def quadrature_grid(cfg: Dict[str, object]) -> tuple[np.ndarray, np.ndarray]:
    u = np.linspace(0.0, float(cfg["quadrature_upper"]), int(cfg["quadrature_points"]))
    step = u[1] - u[0]
    w = np.full_like(u, step)
    w[0] *= 0.5
    w[-1] *= 0.5
    return u, w


def make_value_from_x(mu_theta: float, sigma_i: float, b_i: float, epl: float, cfg: Dict[str, object], quad: tuple[np.ndarray, np.ndarray]):
    u, w = quad
    decay = np.exp(-b_i * u)
    sigma_term = (sigma_i ** 2) / (2.0 * b_i) * (1.0 - np.exp(-2.0 * b_i * u))
    base_weight = float(cfg["average_production"]) * w * np.exp(-float(cfg["risk_free_rate"]) * u + mu_theta + 0.5 * sigma_term)

    def value_from_x(x: float) -> float:
        return float(np.sum(base_weight * np.exp(decay * x)) - epl)

    return value_from_x


def compute_obligor_metrics(
    obligor: Dict[str, float],
    scenario_sector: Dict[str, Dict[str, float]],
    cfg: Dict[str, object],
    quad: tuple[np.ndarray, np.ndarray],
) -> Dict[str, float]:
    sector_row = scenario_sector[(obligor["region"], obligor["sector"])]
    scenario_params = SCENARIO_STRESS_PARAMS[str(sector_row["scenario"])]
    thetas = np.array([sector_row["theta_1"], sector_row["theta_2"], sector_row["theta_3"]], dtype=float)
    theta_scale = float(sector_row.get("theta_scale", 1.0))

    denom = float(cfg["risk_free_rate"]) + obligor["b"] - np.array(cfg["alpha"], dtype=float)
    gamma = theta_scale * thetas / (2.0 * np.array(cfg["beta"], dtype=float) * denom)

    mu_base = obligor["a"] - obligor["b"] * obligor["p0"]
    mu_theta = mu_base + float(np.dot(np.array(cfg["climate_weights"], dtype=float), gamma))

    baseline_gross_fn = make_value_from_x(mu_base, obligor["sigma"], obligor["b"], 0.0, cfg, quad)
    value_0_gross = baseline_gross_fn(obligor["p0"])
    epl = float(sector_row["epl_fraction"]) * value_0_gross
    stressed_value_fn = make_value_from_x(mu_theta, obligor["sigma"], obligor["b"], epl, cfg, quad)
    baseline_value_fn = make_value_from_x(mu_base, obligor["sigma"], obligor["b"], epl, cfg, quad)

    sigma_idio = obligor["sigma"] * math.sqrt(max(1.0 - obligor["rho"] ** 2, 1e-8))
    decay = math.exp(-obligor["b"] * float(cfg["maturity_years"]))
    mu_x_base = decay * obligor["p0"] + mu_base
    mu_x = decay * obligor["p0"] + mu_theta

    ref_default_prob = 1.0 - math.exp(-float(cfg["reference_lambda"]) * float(cfg["maturity_years"]))
    x_threshold = mu_x_base + sigma_idio * NormalDist().inv_cdf(ref_default_prob)
    default_barrier = baseline_value_fn(x_threshold)
    tail_intensity = float(sector_row.get("tail_intensity", 0.0))
    pd_stress_multiplier = 1.0 + float(cfg["pd_tail_scale"]) * (max(tail_intensity, 0.0) ** float(cfg["regime_power"]))
    systemic_tail_loading = (
        scenario_params["jump_scale"]
        * (0.25 + 0.75 * tail_intensity)
        * (0.35 + 0.65 * 0.5 * (abs(obligor["u1"]) + abs(obligor["u2"])))
    )

    return {
        "theta_1": float(sector_row["theta_1"]),
        "theta_2": float(sector_row["theta_2"]),
        "theta_3": float(sector_row["theta_3"]),
        "gamma_1": float(gamma[0]),
        "gamma_2": float(gamma[1]),
        "gamma_3": float(gamma[2]),
        "mu_theta": mu_theta,
        "value_0": stressed_value_fn(obligor["p0"]),
        "epl": epl,
        "x_threshold": x_threshold,
        "default_barrier": default_barrier,
        "mu_x": mu_x,
        "sigma_idio": sigma_idio,
        "tail_intensity": tail_intensity,
        "lgd_stress": float(sector_row.get("lgd_stress", 0.0)),
        "theta_scale": theta_scale,
        "pd_stress_multiplier": pd_stress_multiplier,
        "systemic_tail_loading": systemic_tail_loading,
        "source_scope": str(sector_row["source_scope"]),
    }


def estimate_pds_chunked(rows: List[Dict[str, float]], cfg: Dict[str, object], eigenvalues: np.ndarray, rng: np.random.Generator) -> None:
    if not rows:
        return

    n = len(rows)
    draws = int(cfg["monte_carlo_draws"])
    chunk_size = int(cfg["monte_carlo_chunk_size"])
    counts = np.zeros(n, dtype=np.int64)

    mu_x = np.array([row["mu_x"] for row in rows], dtype=np.float64)
    x_threshold = np.array([row["x_threshold"] for row in rows], dtype=np.float64)
    sigma = np.array([row["sigma"] for row in rows], dtype=np.float64)
    sigma_idio = np.array([row["sigma_idio"] for row in rows], dtype=np.float64)
    u1 = np.array([row["u1"] for row in rows], dtype=np.float64)
    u2 = np.array([row["u2"] for row in rows], dtype=np.float64)

    a_state_offset = ((mu_x - x_threshold) / sigma)[:, None]
    a_state_scale = (sigma_idio / sigma)[:, None]
    systemic_scale_1 = math.sqrt(float(eigenvalues[0])) * u1[:, None]
    systemic_scale_2 = math.sqrt(float(eigenvalues[1])) * u2[:, None]

    for start in range(0, draws, chunk_size):
        size = min(chunk_size, draws - start)
        g1 = rng.standard_normal(size)
        g2 = rng.standard_normal(size)
        z = rng.standard_normal((n, size))
        a_state = a_state_offset + a_state_scale * z
        x_state = systemic_scale_1 * g1[None, :] + systemic_scale_2 * g2[None, :]
        counts += np.count_nonzero(a_state <= x_state, axis=1)

    pd_values = counts / float(draws)
    for i, row in enumerate(rows):
        row["pd"] = float(pd_values[i])
        row.pop("mu_x", None)
        row.pop("sigma_idio", None)


def estimate_pds_analytic(rows: List[Dict[str, float]], eigenvalues: np.ndarray) -> None:
    normal = NormalDist()
    sqrt_lambda_1 = math.sqrt(float(eigenvalues[0]))
    sqrt_lambda_2 = math.sqrt(float(eigenvalues[1]))

    for row in rows:
        sigma = max(float(row["sigma"]), 1e-8)
        a_state_offset = (float(row["mu_x"]) - float(row["x_threshold"])) / sigma
        a_state_scale = float(row["sigma_idio"]) / sigma
        systemic_scale_1 = sqrt_lambda_1 * float(row["u1"])
        systemic_scale_2 = sqrt_lambda_2 * float(row["u2"])
        variance = a_state_scale ** 2 + systemic_scale_1 ** 2 + systemic_scale_2 ** 2
        denom = math.sqrt(max(variance, 1e-12))
        base_pd = float(normal.cdf(-a_state_offset / denom))
        base_pd = min(max(base_pd, 1e-8), 1.0 - 1e-8)
        base_odds = base_pd / (1.0 - base_pd)
        stressed_odds = base_odds * max(float(row.get("pd_stress_multiplier", 1.0)), 1.0)
        row["pd_base"] = round(base_pd, 8)
        row["pd"] = float(stressed_odds / (1.0 + stressed_odds))
        row.pop("mu_x", None)
        row.pop("sigma_idio", None)


def capped_weighted_allocation(weights: np.ndarray, budget: float, cap: float) -> np.ndarray:
    allocations = np.zeros_like(weights, dtype=float)
    active = np.ones(weights.shape[0], dtype=bool)
    remaining_budget = float(budget)
    weights = np.maximum(weights.astype(float, copy=True), 0.0)

    while remaining_budget > 1e-10 and np.any(active):
        active_idx = np.flatnonzero(active)
        active_weights = weights[active_idx]
        total_weight = float(active_weights.sum())
        if total_weight <= 0.0:
            allocations[active_idx] += remaining_budget / active_idx.size
            break

        trial = remaining_budget * active_weights / total_weight
        capped = trial >= cap - 1e-12
        if not np.any(capped):
            allocations[active_idx] += trial
            remaining_budget = 0.0
            break

        capped_idx = active_idx[capped]
        allocations[capped_idx] = cap
        remaining_budget -= cap * capped_idx.size
        active[capped_idx] = False
        weights[capped_idx] = 0.0

    return allocations


def allocate_capital(rows: List[Dict[str, float]], cfg: Dict[str, object]) -> None:
    budget = float(cfg["capital_budget"])
    cap_per_obligor = float(cfg["diversification_cap"]) * budget
    method = str(cfg.get("allocation_method", "greedy_topk"))

    if method == "greedy_topk":
        remaining = budget
        ranked = sorted(rows, key=lambda row: row["score"], reverse=True)
        for row in ranked:
            if remaining <= 0.0:
                row["capital_allocation"] = 0.0
                continue
            allocation = min(cap_per_obligor, remaining)
            row["capital_allocation"] = allocation
            remaining -= allocation
        return

    scores = np.array([float(row["score"]) for row in rows], dtype=float)
    score_std = float(scores.std())
    if score_std <= 1e-12:
        logits = np.zeros_like(scores)
    else:
        logits = (scores - float(scores.mean())) / (score_std * float(cfg["allocation_temperature"]))
    logits = np.clip(logits - float(logits.max()), -50.0, 0.0)
    score_weights = np.exp(logits)
    uniform_weights = np.full_like(score_weights, 1.0 / max(score_weights.size, 1))
    mix = float(cfg.get("allocation_floor_mix", 0.0))
    blended_weights = (1.0 - mix) * score_weights / max(float(score_weights.sum()), 1e-12) + mix * uniform_weights
    allocations = capped_weighted_allocation(blended_weights, budget, cap_per_obligor)
    for row, allocation in zip(rows, allocations):
        row["capital_allocation"] = float(allocation)


def summarize_scenario(rows: List[Dict[str, float]], scenario_name: str) -> Dict[str, object]:
    allocations = np.array([float(row["capital_allocation"]) for row in rows], dtype=float)
    total_capital = float(allocations.sum())
    weights = allocations / max(total_capital, 1e-12)
    pds = np.array([float(row["pd"]) for row in rows], dtype=float)
    etas = np.array([float(row["eta"]) for row in rows], dtype=float)
    scores = np.array([float(row["score"]) for row in rows], dtype=float)
    positive_allocations = allocations > 1e-10
    top_20_share = float(np.sort(allocations)[-20:].sum() / max(total_capital, 1e-12))
    effective_obligors = float(1.0 / np.sum(np.square(weights))) if total_capital > 0.0 else 0.0

    return {
        "scenario": scenario_name,
        "obligors": len(rows),
        "mean_mu_theta": round(float(np.mean([row["mu_theta"] for row in rows])), 6),
        "mean_pd": round(float(np.mean(pds)), 6),
        "mean_tail_intensity": round(float(np.mean([float(row.get("tail_intensity", 0.0)) for row in rows])), 6),
        "mean_epl": round(float(np.mean([float(row.get("epl", 0.0)) for row in rows])), 6),
        "allocated_obligors": int(np.count_nonzero(positive_allocations)),
        "capital_weighted_pd": round(float(np.dot(weights, pds)), 6),
        "capital_weighted_eta": round(float(np.dot(weights, etas)), 6),
        "capital_weighted_score": round(float(np.dot(weights, scores)), 6),
        "effective_obligors": round(effective_obligors, 3),
        "top_20_capital_share": round(top_20_share, 6),
        "top_allocated_sector": top_sector_by_capital(rows),
        "top_allocated_region": top_region_by_capital(rows),
        "total_capital": round(total_capital, 6),
        "source_scope": ", ".join(sorted({str(row["source_scope"]) for row in rows})),
    }


def top_sector_by_capital(rows: List[Dict[str, float]]) -> str:
    sector_totals: Dict[str, float] = {}
    for row in rows:
        sector_totals[row["sector"]] = sector_totals.get(row["sector"], 0.0) + row["capital_allocation"]
    if not sector_totals:
        return ""
    return max(sector_totals.items(), key=lambda item: item[1])[0]


def top_region_by_capital(rows: List[Dict[str, float]]) -> str:
    region_totals: Dict[str, float] = {}
    for row in rows:
        region_totals[row["region"]] = region_totals.get(row["region"], 0.0) + row["capital_allocation"]
    if not region_totals:
        return ""
    return max(region_totals.items(), key=lambda item: item[1])[0]


def summarize_sanity(rows: List[Dict[str, float]], scenario_name: str, cfg: Dict[str, object]) -> Dict[str, object]:
    allocations = np.array([float(row["capital_allocation"]) for row in rows], dtype=float)
    scores = np.array([float(row["score"]) for row in rows], dtype=float)
    pds = np.array([float(row["pd"]) for row in rows], dtype=float)
    max_cap = float(allocations.max(initial=0.0))
    budget = float(cfg["capital_budget"])
    cap_limit = float(cfg["diversification_cap"]) * budget
    total_capital = float(allocations.sum())
    weights = allocations / max(total_capital, 1e-12)
    effective_obligors = float(1.0 / np.sum(np.square(weights))) if total_capital > 0.0 else 0.0
    top_20_share = float(np.sort(allocations)[-20:].sum() / max(total_capital, 1e-12))
    score_allocation_corr = float(np.corrcoef(scores, allocations)[0, 1]) if allocations.std() > 1e-12 and scores.std() > 1e-12 else 0.0
    pd_allocation_corr = float(np.corrcoef(pds, allocations)[0, 1]) if allocations.std() > 1e-12 and pds.std() > 1e-12 else 0.0

    return {
        "scenario": scenario_name,
        "total_capital_ok": abs(total_capital - budget) < 1e-8,
        "cap_constraint_ok": max_cap <= cap_limit + 1e-8,
        "allocated_obligors": int(np.count_nonzero(allocations > 1e-10)),
        "max_allocation": round(max_cap, 6),
        "cap_limit": round(cap_limit, 6),
        "effective_obligors": round(effective_obligors, 3),
        "top_20_capital_share": round(top_20_share, 6),
        "score_allocation_corr": round(score_allocation_corr, 6),
        "pd_allocation_corr": round(pd_allocation_corr, 6),
    }


def summarize_sector_allocations(rows: List[Dict[str, float]], scenario_name: str) -> List[Dict[str, object]]:
    grouped: Dict[str, List[Dict[str, float]]] = {}
    for row in rows:
        grouped.setdefault(row["sector"], []).append(row)

    summary_rows: List[Dict[str, object]] = []
    for sector, items in grouped.items():
        total_capital = float(sum(item["capital_allocation"] for item in items))
        if total_capital <= 0.0:
            continue
        summary_rows.append(
            {
                "scenario": scenario_name,
                "sector": sector,
                "obligor_count": len(items),
                "total_capital": round(total_capital, 6),
                "avg_pd": round(float(np.mean([item["pd"] for item in items])), 6),
                "avg_mu_theta": round(float(np.mean([item["mu_theta"] for item in items])), 6),
                "avg_eta": round(float(np.mean([item["eta"] for item in items])), 6),
                "avg_score": round(float(np.mean([item["score"] for item in items])), 6),
            }
        )

    summary_rows.sort(key=lambda row: (-row["total_capital"], row["sector"]))
    return summary_rows


def summarize_region_allocations(rows: List[Dict[str, float]], scenario_name: str) -> List[Dict[str, object]]:
    grouped: Dict[str, List[Dict[str, float]]] = {}
    for row in rows:
        grouped.setdefault(row["region"], []).append(row)

    summary_rows: List[Dict[str, object]] = []
    for region, items in grouped.items():
        total_capital = float(sum(item["capital_allocation"] for item in items))
        if total_capital <= 0.0:
            continue
        summary_rows.append(
            {
                "scenario": scenario_name,
                "region": region,
                "obligor_count": len(items),
                "total_capital": round(total_capital, 6),
                "avg_pd": round(float(np.mean([item["pd"] for item in items])), 6),
                "avg_mu_theta": round(float(np.mean([item["mu_theta"] for item in items])), 6),
                "avg_eta": round(float(np.mean([item["eta"] for item in items])), 6),
                "avg_score": round(float(np.mean([item["score"] for item in items])), 6),
            }
        )

    summary_rows.sort(key=lambda row: (-row["total_capital"], row["region"]))
    return summary_rows


def expected_shortfall(losses: np.ndarray, level: float) -> float:
    threshold = float(np.quantile(losses, level))
    tail = losses[losses >= threshold]
    if tail.size == 0:
        return threshold
    return float(np.mean(tail))


def simulate_loss_distribution(
    rows: List[Dict[str, float]],
    scenario_name: str,
    eigenvalues: np.ndarray,
    cfg: Dict[str, object],
    rng: np.random.Generator,
    store_samples: bool = True,
) -> tuple[List[Dict[str, object]], Dict[str, object]]:
    if not rows:
        return [], {
            "scenario": scenario_name,
            "mean_loss": 0.0,
            "std_loss": 0.0,
            "p50_loss": 0.0,
            "var95_loss": 0.0,
            "var99_loss": 0.0,
            "es95_loss": 0.0,
            "es99_loss": 0.0,
            "mean_loss_pct": 0.0,
            "var95_loss_pct": 0.0,
            "var99_loss_pct": 0.0,
            "es95_loss_pct": 0.0,
            "es99_loss_pct": 0.0,
        }

    draws = int(cfg["loss_distribution_draws"])
    chunk_size = int(cfg["loss_distribution_chunk_size"])
    budget = float(cfg["capital_budget"])
    lgd = float(cfg.get("loss_given_default", 1.0))
    scenario_params = SCENARIO_STRESS_PARAMS[scenario_name]
    regime_power = float(cfg["regime_power"])
    loss_factor_df = 7.0

    mu_x = np.array(
        [
            math.exp(-float(row["b"]) * float(cfg["maturity_years"])) * float(row["p0"]) + float(row["mu_theta"])
            for row in rows
        ],
        dtype=np.float64,
    )
    x_threshold = np.array([float(row["x_threshold"]) for row in rows], dtype=np.float64)
    sigma = np.maximum(np.array([float(row["sigma"]) for row in rows], dtype=np.float64), 1e-8)
    sigma_idio = sigma * np.sqrt(np.maximum(1.0 - np.square(np.array([float(row["rho"]) for row in rows], dtype=np.float64)), 1e-8))
    u1 = np.array([float(row["u1"]) for row in rows], dtype=np.float64)
    u2 = np.array([float(row["u2"]) for row in rows], dtype=np.float64)
    exposures = lgd * np.array([float(row["capital_allocation"]) for row in rows], dtype=np.float64)
    tail_intensity = np.array([float(row.get("tail_intensity", 0.0)) for row in rows], dtype=np.float64)
    lgd_stress = np.array([float(row.get("lgd_stress", 0.0)) for row in rows], dtype=np.float64)
    systemic_tail_loading = np.array([float(row.get("systemic_tail_loading", 0.0)) for row in rows], dtype=np.float64)
    exposures = exposures * (1.0 + 0.08 * lgd_stress)

    a_state_offset = ((mu_x - x_threshold) / sigma)[:, None]
    a_state_scale = (sigma_idio / sigma)[:, None]
    systemic_scale_1 = math.sqrt(float(eigenvalues[0])) * u1[:, None]
    systemic_scale_2 = math.sqrt(float(eigenvalues[1])) * u2[:, None]

    losses: List[np.ndarray] = []
    for start in range(0, draws, chunk_size):
        size = min(chunk_size, draws - start)
        scale_mix = np.sqrt(loss_factor_df / np.maximum(rng.chisquare(loss_factor_df, size=size), 1e-8))
        g1 = rng.standard_normal(size) * scale_mix
        g2 = rng.standard_normal(size) * scale_mix
        z = rng.standard_normal((len(rows), size))
        regime_radius = np.sqrt(np.square(g1) + np.square(g2))
        regime_excess = np.maximum(regime_radius - float(scenario_params["regime_threshold"]), 0.0)
        regime_jump = np.power(regime_excess, regime_power)
        a_state = a_state_offset + a_state_scale * z
        x_state = (
            systemic_scale_1 * g1[None, :]
            + systemic_scale_2 * g2[None, :]
            + systemic_tail_loading[:, None] * regime_jump[None, :]
        )
        defaults = a_state <= x_state
        cascade_trigger = np.maximum(defaults.mean(axis=0) - 0.28, 0.0)
        if np.any(cascade_trigger > 0.0):
            margin = a_state - x_state
            cascade_penalty = (
                0.55
                * scenario_params["jump_scale"]
                * (0.15 + tail_intensity)[:, None]
                * cascade_trigger[None, :]
            )
            defaults = defaults | (margin <= cascade_penalty)
        loss_multiplier = 1.0 + scenario_params["lgd_jump_scale"] * lgd_stress[:, None] * regime_jump[None, :]
        losses.append(np.sum(exposures[:, None] * loss_multiplier * defaults.astype(np.float64), axis=0))

    loss_values = np.concatenate(losses)
    loss_pct = 100.0 * loss_values / max(budget, 1e-12)
    summary = {
        "scenario": scenario_name,
        "mean_loss": round(float(np.mean(loss_values)), 6),
        "std_loss": round(float(np.std(loss_values)), 6),
        "p50_loss": round(float(np.quantile(loss_values, 0.5)), 6),
        "var95_loss": round(float(np.quantile(loss_values, 0.95)), 6),
        "var99_loss": round(float(np.quantile(loss_values, 0.99)), 6),
        "es95_loss": round(expected_shortfall(loss_values, 0.95), 6),
        "es99_loss": round(expected_shortfall(loss_values, 0.99), 6),
        "mean_loss_pct": round(float(np.mean(loss_pct)), 6),
        "var95_loss_pct": round(float(np.quantile(loss_pct, 0.95)), 6),
        "var99_loss_pct": round(float(np.quantile(loss_pct, 0.99)), 6),
        "es95_loss_pct": round(expected_shortfall(loss_pct, 0.95), 6),
        "es99_loss_pct": round(expected_shortfall(loss_pct, 0.99), 6),
    }
    if store_samples:
        sample_rows = [
            {
                "scenario": scenario_name,
                "draw_id": draw_id + 1,
                "loss": round(float(loss), 6),
                "loss_pct": round(float(loss_pct_value), 6),
            }
            for draw_id, (loss, loss_pct_value) in enumerate(zip(loss_values, loss_pct))
        ]
    else:
        sample_rows = []
    return sample_rows, summary


def run_analysis(project_root: Path | str, config: Dict[str, object] | None = None) -> Dict[str, object]:
    cfg = dict(DEFAULT_CONFIG)
    if config:
        cfg.update(config)

    project_root = Path(project_root).resolve()
    data_dir = project_root / "ngfs"
    selected_regions: Sequence[str] = ()
    if cfg.get("region_scope") == "north_america":
        selected_regions = cfg["north_america_regions"]

    scenario_inputs = {
        "DAPS": prepare_direct_impacts(
            data_dir / "direct_impacts_daps_IIASA_2025_07_02.xlsx",
            raw_scenarios=("DAPS_AFR_R", "DAPS_ASIA", "DAPS_EUR", "DAPS_NAM", "DAPS_OCE", "DAPS_SAM")
            if not selected_regions
            else "DAPS_NAM",
            scenario_label="DAPS",
            regions=selected_regions,
            year_col=str(cfg["analysis_year"]),
            cfg=cfg,
        ),
        "DiRe": prepare_direct_impacts(
            data_dir / "direct_impacts_dire_IIASA_2025_07_02.xlsx",
            raw_scenarios="DiRe",
            scenario_label="DiRe",
            regions=selected_regions,
            year_col=str(cfg["analysis_year"]),
            cfg=cfg,
        ),
        "HWTP": prepare_climacred(
            data_dir / "CLIMACRED_IIASA_2025_07_02.xlsx",
            raw_scenario="HWTP",
            scenario_label="HWTP",
            regions=selected_regions,
            year_col=str(cfg["analysis_year"]),
            cfg=cfg,
        ),
        "SWUC": prepare_climacred(
            data_dir / "CLIMACRED_IIASA_2025_07_02.xlsx",
            raw_scenario="SWUC",
            scenario_label="SWUC",
            regions=selected_regions,
            year_col=str(cfg["analysis_year"]),
            cfg=cfg,
        ),
    }

    loading_map, eigenvalues, sector_list = build_sector_loadings(scenario_inputs)
    portfolio = build_portfolio(sector_list, loading_map, cfg)
    quad = quadrature_grid(cfg)

    scenario_results: Dict[str, List[Dict[str, float]]] = {}
    scenario_summary: List[Dict[str, object]] = []
    sanity_summary: List[Dict[str, object]] = []
    top_sector_allocations: Dict[str, List[Dict[str, object]]] = {}
    top_region_allocations: Dict[str, List[Dict[str, object]]] = {}
    loss_summary: List[Dict[str, object]] = []
    loss_distribution_rows: List[Dict[str, object]] = []
    source_notes: List[str] = []

    for offset, scenario_name in enumerate(("DAPS", "DiRe", "HWTP", "SWUC"), start=1):
        scenario_sector = {
            (row["region"], row["sector"]): row
            for row in scenario_inputs[scenario_name]["sector_rows"]
            if (row["region"], row["sector"]) in sector_list
        }
        rng = np.random.default_rng(int(cfg["seed"]) + 100 * offset)
        scenario_rows: List[Dict[str, float]] = []

        for obligor in portfolio:
            metrics = compute_obligor_metrics(obligor, scenario_sector, cfg, quad)
            row = dict(obligor)
            row.update(metrics)
            row["scenario"] = scenario_name
            scenario_rows.append(row)

        if str(cfg.get("pd_method", "monte_carlo")) == "analytic_gaussian":
            estimate_pds_analytic(scenario_rows, eigenvalues)
        else:
            estimate_pds_chunked(scenario_rows, cfg, eigenvalues, rng)
        for row in scenario_rows:
            row["score"] = row["eta"] * (1.0 - row["pd"])
        allocate_capital(scenario_rows, cfg)
        scenario_results[scenario_name] = scenario_rows
        scenario_summary.append(summarize_scenario(scenario_rows, scenario_name))
        sanity_summary.append(summarize_sanity(scenario_rows, scenario_name, cfg))
        top_sector_allocations[scenario_name] = summarize_sector_allocations(scenario_rows, scenario_name)
        top_region_allocations[scenario_name] = summarize_region_allocations(scenario_rows, scenario_name)
        loss_rows, loss_stats = simulate_loss_distribution(
            scenario_rows,
            scenario_name,
            eigenvalues,
            cfg,
            np.random.default_rng(int(cfg["seed"]) + 1_000 * offset),
            store_samples=bool(cfg.get("store_loss_distribution_rows", True)),
        )
        loss_distribution_rows.extend(loss_rows)
        loss_summary.append(loss_stats)
        source_notes.append(f"{scenario_name}: {scenario_inputs[scenario_name]['source_scope']}")

    flat_rows = [row for scenario_rows in scenario_results.values() for row in scenario_rows] if bool(cfg.get("store_obligor_rows", True)) else []

    return {
        "config": cfg,
        "source_notes": source_notes,
        "sector_list": sector_list,
        "eigenvalues": [float(x) for x in eigenvalues],
        "scenario_summary": scenario_summary,
        "sanity_summary": sanity_summary,
        "top_sector_allocations": top_sector_allocations,
        "top_region_allocations": top_region_allocations,
        "loss_summary": loss_summary,
        "loss_distribution_rows": loss_distribution_rows,
        "obligor_rows": flat_rows,
    }


def run_r_sensitivity(
    project_root: Path | str,
    rate_grid: Sequence[float] | None = None,
    config: Dict[str, object] | None = None,
) -> List[Dict[str, object]]:
    cfg = dict(DEFAULT_CONFIG)
    if config:
        cfg.update(config)

    if rate_grid is None:
        rate_grid = [float(x) for x in cfg["sensitivity_rate_grid"]]

    sensitivity_rows: List[Dict[str, object]] = []
    for rate in rate_grid:
        run_cfg = dict(cfg)
        run_cfg["risk_free_rate"] = float(rate)
        run_cfg["loss_distribution_draws"] = int(cfg["sensitivity_loss_distribution_draws"])
        run_cfg["store_loss_distribution_rows"] = False
        run_cfg["store_obligor_rows"] = False
        results = run_analysis(project_root, run_cfg)

        scenario_lookup = {row["scenario"]: row for row in results["scenario_summary"]}
        loss_lookup = {row["scenario"]: row for row in results["loss_summary"]}
        sanity_lookup = {row["scenario"]: row for row in results["sanity_summary"]}

        for scenario in SCENARIO_ORDER:
            scenario_row = scenario_lookup[scenario]
            loss_row = loss_lookup[scenario]
            sanity_row = sanity_lookup[scenario]
            sensitivity_rows.append(
                {
                    "risk_free_rate": round(float(rate), 6),
                    "scenario": scenario,
                    "capital_weighted_pd": scenario_row["capital_weighted_pd"],
                    "capital_weighted_score": scenario_row["capital_weighted_score"],
                    "effective_obligors": scenario_row["effective_obligors"],
                    "top_20_capital_share": scenario_row["top_20_capital_share"],
                    "mean_loss_pct": loss_row["mean_loss_pct"],
                    "var95_loss_pct": loss_row["var95_loss_pct"],
                    "es95_loss_pct": loss_row["es95_loss_pct"],
                    "top_allocated_sector": scenario_row["top_allocated_sector"],
                    "max_allocation": sanity_row["max_allocation"],
                }
            )

    return sensitivity_rows


def write_csv(path: Path, rows: List[Dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("")
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_outputs(results: Dict[str, object], output_dir: Path | str) -> None:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    write_csv(output_dir / "scenario_summary.csv", list(results["scenario_summary"]))
    write_csv(output_dir / "allocation_sanity.csv", list(results["sanity_summary"]))
    write_csv(output_dir / "loss_summary.csv", list(results["loss_summary"]))
    write_csv(
        output_dir / "top_sector_allocations.csv",
        [row for scenario in results["top_sector_allocations"].values() for row in scenario],
    )
    if "top_region_allocations" in results:
        write_csv(
            output_dir / "top_region_allocations.csv",
            [row for scenario in results["top_region_allocations"].values() for row in scenario],
        )
    if "r_sensitivity_rows" in results:
        write_csv(output_dir / "r_sensitivity_summary.csv", list(results["r_sensitivity_rows"]))
    write_csv(output_dir / "loss_distribution_samples.csv", list(results["loss_distribution_rows"]))
    write_csv(output_dir / "obligor_results.csv", list(results["obligor_rows"]))

    notes = {
        "source_notes": list(results["source_notes"]),
        "eigenvalues": list(results["eigenvalues"]),
        "eta_formula": "eta = r + eta_spread * minmax(winsorized(a / b))",
        "pd_method": str(results["config"]["pd_method"]),
        "monte_carlo_draws": int(results["config"]["monte_carlo_draws"]),
        "allocation_method": str(results["config"]["allocation_method"]),
        "n_obligors": int(results["config"]["n_obligors"]),
        "loss_distribution_draws": int(results["config"]["loss_distribution_draws"]),
        "loss_given_default": float(results["config"]["loss_given_default"]),
        "loss_engine": "t-factor loss simulation with scenario-specific regime jumps, LGD stress, and cascade amplification",
        "scenario_stress_design": "tail-aware sector aggregation, nonzero physical EPL, nonlinear PD stress multiplier",
        "portfolio_design": "synthetic 5,000-firm sector-region portfolio built on shared region-sector entities across scenarios",
    }
    if "r_sensitivity_rows" in results:
        notes["sensitivity_rate_grid"] = [float(row["risk_free_rate"]) for row in results["r_sensitivity_rows"][::len(SCENARIO_ORDER)]]
        notes["sensitivity_loss_distribution_draws"] = int(results["config"]["sensitivity_loss_distribution_draws"])
    (output_dir / "notes.json").write_text(json.dumps(notes, indent=2), encoding="utf-8")


def format_table(rows: List[Dict[str, object]], columns: Sequence[str] | None = None, limit: int | None = None) -> str:
    if not rows:
        return "(no rows)"
    if limit is not None:
        rows = rows[:limit]
    if columns is None:
        columns = list(rows[0].keys())

    prepared = []
    widths = {column: len(str(column)) for column in columns}
    for row in rows:
        prepared_row = {}
        for column in columns:
            value = row.get(column, "")
            prepared_row[column] = str(value)
            widths[column] = max(widths[column], len(prepared_row[column]))
        prepared.append(prepared_row)

    header = " | ".join(str(column).ljust(widths[column]) for column in columns)
    separator = "-+-".join("-" * widths[column] for column in columns)
    body = [
        " | ".join(prepared_row[column].ljust(widths[column]) for column in columns)
        for prepared_row in prepared
    ]
    return "\n".join([header, separator] + body)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    results = run_analysis(root)
    results["r_sensitivity_rows"] = run_r_sensitivity(root, config=results["config"])
    write_outputs(results, root / "outputs" / "python_allocation")

    print("Scenario summary")
    print(format_table(results["scenario_summary"]))
    print()
    print("Sanity summary")
    print(format_table(results["sanity_summary"]))
    print()
    print("Loss summary")
    print(format_table(results["loss_summary"]))
    print()
    print("Rate sensitivity summary")
    print(format_table(results["r_sensitivity_rows"], limit=12))
