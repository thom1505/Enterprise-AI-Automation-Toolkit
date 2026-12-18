from pathlib import Path
import os
import json
import hashlib
import time
import math

import numpy as np
import pandas as pd

from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

workspace = Path(os.environ["BRIDGEWELL_R7C"])
snapshot = workspace / "r7b_snapshot"
source = snapshot / "results"

out = workspace / "robustness_results"

if out.exists():
    raise RuntimeError(
        "Results directory already exists. "
        "Preserve it before starting another run."
    )

out.mkdir()
figures = out / "figures"
figures.mkdir()

started = time.perf_counter()

SEED = 271218
BOOTSTRAP_SEED = 271219
B = 10000

YEARS = list(range(2016, 2025))

FEATURES = [
    "target_year", "lag1", "lag2", "lag3"
]

ALPHAS = [0.01, 0.1, 1.0, 10.0, 100.0]

METHODS = [
    "persistence",
    "drift",
    "ridge",
    "rf",
    "ridge_nested"
]

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save_json(name, data):
    (out / name).write_text(
        json.dumps(data, indent=2, allow_nan=False),
        encoding="utf-8"
    )

def save_csv(name, data):
    data.to_csv(out / name, index=False)

print("\n=== GATE 1: FROZEN SOURCE VERIFICATION ===")

manifest = json.loads(
    (workspace / "snapshot_manifest.json").read_text(
        encoding="utf-8"
    )
)

for entry in manifest:
    path = snapshot / entry["file"]

    if not path.is_file():
        raise RuntimeError(f"Missing snapshot file: {path}")

    if sha256(path) != entry["sha256"]:
        raise RuntimeError(f"Snapshot hash mismatch: {path}")

print("SNAPSHOT INTEGRITY: PASS")

panel = pd.read_csv(source / "model_panel.csv")
obs = pd.read_csv(source / "observations.csv")

expected_columns = {
    "iso3", "target_year", "split",
    "lag1", "lag2", "lag3", "target"
}

assert expected_columns.issubset(panel.columns)
assert len(panel) == 295
assert len(obs) == 350

assert not panel.duplicated(
    ["iso3", "target_year"]
).any()

assert not obs.duplicated(
    ["iso3", "year"]
).any()

assert np.isfinite(
    panel[FEATURES + ["target"]].to_numpy()
).all()

assert panel[
    ["lag1", "lag2", "lag3", "target"]
].apply(
    lambda col: col.between(0, 100).all()
).all()

panel = panel.sort_values(
    ["target_year", "iso3"]
).reset_index(drop=True)

countries = sorted(panel.iso3.unique())

assert len(countries) == 14

# Independently check panel values against
# the frozen source observation table.

lookup = obs.set_index(
    ["iso3", "year"]
)["value"]

for row in panel.itertuples(index=False):

    values = [
        (row.target_year, row.target),
        (row.target_year - 1, row.lag1),
        (row.target_year - 2, row.lag2),
        (row.target_year - 3, row.lag3)
    ]

    for year, value in values:

        original = lookup.loc[(row.iso3, year)]

        if not np.isclose(
            original, value,
            rtol=0, atol=1e-9
        ):
            raise RuntimeError(
                f"Lag reconciliation failed: "
                f"{row.iso3}, {year}"
            )

print("SOURCE AND LAG RECONCILIATION: PASS")
print("Eligible rows:", len(panel))
print("Countries:", len(countries))

print("\n=== GATE 2: EXECUTION PROTOCOL ===")

protocol = {
    "release": "R7c",
    "classification": "EXPLORATORY_ROBUSTNESS_EXTENSION",
    "evaluation_years": YEARS,
    "features": FEATURES,
    "minimum_training_rows": 70,
    "minimum_training_countries": 8,
    "fixed_ridge_alpha": 1.0,
    "nested_alpha_grid": ALPHAS,
    "nested_validation_years": 3,
    "minimum_inner_windows": 2,
    "random_forest": {
        "n_estimators": 128,
        "max_depth": 5,
        "min_samples_leaf": 3
    },
    "model_seed": SEED,
    "bootstrap_seed": BOOTSTRAP_SEED,
    "bootstrap_iterations": B,
    "primary_contrast": "ridge_minus_drift_MAE",
    "bootstrap_type": "paired_percentile_fixed_predictions",
    "engine": "scikit-learn_direct",
    "prediction_bounds": [0, 100],
    "geographic_design": (
        "Exclude held country from fitting and "
        "nested parameter selection"
    ),
    "source_sha256": sha256(source / "raw_wdi.json")
}

save_json("execution_protocol.json", protocol)

def eligible(train):

    return (
        len(train) >= 70
        and train.iso3.nunique() >= 8
    )

def clipped(values):

    return np.clip(
        np.asarray(values, dtype=float),
        0.0, 100.0
    )

def ridge_predict(train, test, alpha):

    model = Ridge(alpha=alpha)

    model.fit(
        train[FEATURES],
        train["target"]
    )

    return model.predict(test[FEATURES])

def select_alpha(train, outer_year):

    scores = {}

    inner_years = range(
        outer_year - 3,
        outer_year
    )

    valid_windows = []

    for year in inner_years:

        fit = train[
            train.target_year < year
        ]

        val = train[
            train.target_year == year
        ]

        if eligible(fit) and len(val):

            assert fit.target_year.max() < year
            assert year < outer_year

            valid_windows.append((fit, val))

    if len(valid_windows) < 2:

        raise RuntimeError(
            f"Insufficient nested windows: {outer_year}"
        )

    for alpha in ALPHAS:

        errors = []

        for fit, val in valid_windows:

            pred = clipped(
                ridge_predict(fit, val, alpha)
            )

            errors.extend(
                np.abs(
                    pred - val.target.to_numpy()
                )
            )

        scores[alpha] = float(np.mean(errors))

    selected = min(
        ALPHAS,
        key=lambda alpha: (scores[alpha], alpha)
    )

    return selected, scores

predictions = []
folds = []
tuning = []

def evaluate_fold(train, test, year, design, held=None):

    if not eligible(train):

        raise RuntimeError(
            f"Insufficient training data: {design}, {year}, {held}"
        )

    if test.empty:
        return

    assert train.target_year.max() < year
    assert test.target_year.eq(year).all()

    train_keys = set(zip(
        train.iso3,
        train.target_year
    ))

    test_keys = set(zip(
        test.iso3,
        test.target_year
    ))

    assert not train_keys.intersection(test_keys)

    if held is not None:

        assert held not in set(train.iso3)
        assert set(test.iso3) == {held}

    alpha, scores = select_alpha(train, year)

    forest = RandomForestRegressor(
        n_estimators=128,
        max_depth=5,
        min_samples_leaf=3,
        random_state=SEED,
        n_jobs=1
    )

    forest.fit(
        train[FEATURES],
        train.target
    )

    estimates = {
        "persistence": test.lag1.to_numpy(),
        "drift": (
            2 * test.lag1 - test.lag2
        ).to_numpy(),
        "ridge": ridge_predict(train, test, 1.0),
        "rf": forest.predict(test[FEATURES]),
        "ridge_nested": ridge_predict(
            train, test, alpha
        )
    }

    folds.append({
        "design": design,
        "year": year,
        "held_country": held or "",
        "training_rows": len(train),
        "training_countries": train.iso3.nunique(),
        "training_max_year": int(train.target_year.max()),
        "test_rows": len(test),
        "selected_alpha": alpha
    })

    for candidate, score in scores.items():

        tuning.append({
            "design": design,
            "year": year,
            "held_country": held or "",
            "alpha": candidate,
            "inner_mae": score,
            "selected": candidate == alpha
        })

    for method, raw in estimates.items():

        assert np.isfinite(raw).all()

        bounded = clipped(raw)

        for row, before, after in zip(
            test.itertuples(index=False),
            raw,
            bounded
        ):

            predictions.append({
                "design": design,
                "iso3": row.iso3,
                "target_year": year,
                "method": method,
                "actual": float(row.target),
                "raw_prediction": float(before),
                "prediction": float(after),
                "error": float(after - row.target),
                "absolute_error": float(
                    abs(after - row.target)
                ),
                "clipped": bool(before != after)
            })

print("\n=== PHASE R7C.2: ROLLING-ORIGIN VALIDATION ===")

for year in YEARS:

    train = panel[panel.target_year < year]
    test = panel[panel.target_year == year]

    assert not test.empty

    evaluate_fold(
        train, test, year, "rolling"
    )

    print(
        f"{year}: train={len(train)}, "
        f"test={len(test)} PASS"
    )

print("\n=== PHASE R7C.4: GEOGRAPHIC GENERALISATION ===")

for held in countries:

    for year in YEARS:

        train = panel[
            (panel.target_year < year)
            & (panel.iso3 != held)
        ]

        test = panel[
            (panel.target_year == year)
            & (panel.iso3 == held)
        ]

        evaluate_fold(
            train, test, year, "loco", held
        )

    print(f"{held}: geographic holdout complete")

pred = pd.DataFrame(predictions)

assert not pred.duplicated([
    "design", "iso3", "target_year", "method"
]).any()

assert pred.prediction.between(0, 100).all()

assert pred.groupby([
    "design", "iso3", "target_year"
]).method.nunique().eq(len(METHODS)).all()

save_csv("all_predictions.csv", pred)
save_csv("fold_inventory.csv", pd.DataFrame(folds))
save_csv("nested_tuning.csv", pd.DataFrame(tuning))

print("\n=== GATE 3: METRIC RECONSTRUCTION ===")

def metrics(group):

    error = (
        group.prediction.to_numpy()
        - group.actual.to_numpy()
    )

    return {
        "n": len(group),
        "countries": group.iso3.nunique(),
        "mae": float(np.mean(np.abs(error))),
        "rmse": float(np.sqrt(np.mean(error ** 2))),
        "bias": float(np.mean(error)),
        "macro_country_mae": float(
            group.groupby("iso3")
            .absolute_error.mean().mean()
        ),
        "clipped": int(group.clipped.sum())
    }

overall = []

for (design, method), group in pred.groupby(
    ["design", "method"]
):

    result = metrics(group)

    # Independent scalar arithmetic check.

    errors = [
        float(p) - float(a)
        for p, a in zip(
            group.prediction,
            group.actual
        )
    ]

    independent_mae = math.fsum(
        abs(e) for e in errors
    ) / len(errors)

    independent_rmse = math.sqrt(
        math.fsum(e * e for e in errors)
        / len(errors)
    )

    assert math.isclose(
        result["mae"], independent_mae,
        abs_tol=1e-10
    )

    assert math.isclose(
        result["rmse"], independent_rmse,
        abs_tol=1e-10
    )

    overall.append({
        "design": design,
        "method": method,
        **result
    })

overall = pd.DataFrame(overall)

for design in overall.design.unique():

    base = overall.loc[
        (overall.design == design)
        & (overall.method == "persistence"),
        "mae"
    ].iloc[0]

    assert base > 0

    mask = overall.design == design

    overall.loc[mask, "persistence_skill_pct"] = (
        100 * (1 - overall.loc[mask, "mae"] / base)
    )

save_csv("overall_metrics.csv", overall)

print(overall.round(4).to_string(index=False))

annual = []

for (design, year, method), group in pred.groupby(
    ["design", "target_year", "method"]
):

    annual.append({
        "design": design,
        "year": year,
        "method": method,
        **metrics(group)
    })

annual = pd.DataFrame(annual)

save_csv("annual_metrics.csv", annual)

country = []

for (design, iso3, method), group in pred.groupby(
    ["design", "iso3", "method"]
):

    country.append({
        "design": design,
        "iso3": iso3,
        "method": method,
        **metrics(group)
    })

country = pd.DataFrame(country)

save_csv("country_metrics.csv", country)

print("INDEPENDENT ARITHMETIC CHECK: PASS")

print("\n=== PHASE R7C.3: CLUSTERED UNCERTAINTY ===")

bootstrap_summary = []
bootstrap_draws = []

for design in ["rolling", "loco"]:

    wide = pred[
        pred.design == design
    ].pivot(
        index=["iso3", "target_year"],
        columns="method",
        values="absolute_error"
    )

    assert not wide.isna().any().any()

    country_index = wide.index.get_level_values("iso3")
    year_index = wide.index.get_level_values("target_year")

    c_codes, c_labels = pd.factorize(country_index)
    y_codes, y_labels = pd.factorize(year_index)

    nc = len(c_labels)
    ny = len(y_labels)

    rng = np.random.default_rng(BOOTSTRAP_SEED)

    for contrast in [
        ("ridge", "drift"),
        ("ridge", "persistence"),
        ("ridge_nested", "drift"),
        ("rf", "drift")
    ]:

        left, right = contrast

        delta = (
            wide[left] - wide[right]
        ).to_numpy()

        point = float(delta.mean())

        for kind in [
            "country",
            "year",
            "crossed"
        ]:

            draws = []
            attempts = 0

            while len(draws) < B:

                attempts += 1

                if attempts > B * 20:
                    raise RuntimeError(
                        "Excessive empty bootstrap samples"
                    )

                weights = np.ones(len(delta))

                if kind in ("country", "crossed"):

                    counts = rng.multinomial(
                        nc, np.full(nc, 1 / nc)
                    )

                    weights *= counts[c_codes]

                if kind in ("year", "crossed"):

                    counts = rng.multinomial(
                        ny, np.full(ny, 1 / ny)
                    )

                    weights *= counts[y_codes]

                if weights.sum() == 0:
                    continue

                draws.append(
                    float(
                        np.average(
                            delta,
                            weights=weights
                        )
                    )
                )

            lo, hi = np.quantile(
                draws, [0.025, 0.975]
            )

            interpretation = (
                "lower_MAE_for_left"
                if hi < 0
                else "higher_MAE_for_left"
                if lo > 0
                else "interval_includes_zero"
            )

            bootstrap_summary.append({
                "design": design,
                "contrast": f"{left}_minus_{right}",
                "cluster": kind,
                "point_difference": point,
                "lower_95": float(lo),
                "upper_95": float(hi),
                "countries": nc,
                "years": ny,
                "iterations": B,
                "empty_draws": attempts - B,
                "interpretation": interpretation
            })

            for i, value in enumerate(draws):

                bootstrap_draws.append({
                    "design": design,
                    "contrast": f"{left}_minus_{right}",
                    "cluster": kind,
                    "iteration": i + 1,
                    "difference": value
                })

            print(
                f"{design} | {left}-{right} | {kind}: "
                f"{point:.4f} "
                f"[{lo:.4f}, {hi:.4f}]"
            )

boot = pd.DataFrame(bootstrap_summary)

save_csv("bootstrap_intervals.csv", boot)

save_csv(
    "bootstrap_draws.csv",
    pd.DataFrame(bootstrap_draws)
)

print("\n=== PHASE R7C.6: SCIENTIFIC FIGURES ===")

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 140
})

def finish(fig, name):

    fig.tight_layout()

    fig.savefig(
        figures / name,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)

# Figure 1: annual model performance.

fig, ax = plt.subplots(figsize=(10, 5))

for method in METHODS:

    data = annual[
        (annual.design == "rolling")
        & (annual.method == method)
    ]

    ax.plot(
        data.year,
        data.mae,
        marker="o",
        label=method
    )

ax.set_title("Rolling-origin annual model performance")
ax.set_ylabel("MAE (percentage points)")
ax.set_xlabel("Evaluation year")
ax.legend(ncol=2)
ax.grid(alpha=0.2)

finish(fig, "01_annual_model_performance.png")

# Figure 2: overall model comparison.

fig, ax = plt.subplots(figsize=(10, 5))

table = overall.pivot(
    index="method",
    columns="design",
    values="mae"
).reindex(METHODS)

table.plot.bar(ax=ax, rot=20)

ax.set_title("Temporal versus geographic validation")
ax.set_ylabel("MAE (percentage points)")
ax.set_xlabel("Estimation method")

finish(fig, "02_geographic_generalisation.png")

# Figure 3: uncertainty intervals.

fig, ax = plt.subplots(figsize=(10, 6))

data = boot[
    boot.contrast == "ridge_minus_drift"
].reset_index(drop=True)

for i, row in data.iterrows():

    ax.hlines(
        i, row.lower_95, row.upper_95,
        linewidth=2
    )

    ax.scatter(row.point_difference, i)

ax.axvline(0, linestyle="--", color="black")

ax.set_yticks(
    range(len(data)),
    [
        f"{r.design} / {r.cluster}"
        for r in data.itertuples()
    ]
)

ax.set_xlabel("Ridge minus drift MAE (percentage points)")
ax.set_title("Paired clustered bootstrap intervals")

finish(fig, "03_clustered_uncertainty.png")

# Figure 4: country-year error difference.

wide = pred[
    pred.design == "rolling"
].pivot(
    index=["iso3", "target_year"],
    columns="method",
    values="absolute_error"
)

heat = (
    wide.ridge - wide.drift
).unstack("target_year")

fig, ax = plt.subplots(figsize=(11, 7))

limit = max(
    float(np.nanmax(np.abs(heat.to_numpy()))),
    1e-9
)

image = ax.imshow(
    heat.to_numpy(),
    aspect="auto",
    cmap="RdBu_r",
    vmin=-limit,
    vmax=limit
)

ax.set_xticks(
    range(len(heat.columns)),
    heat.columns
)

ax.set_yticks(
    range(len(heat.index)),
    heat.index
)

ax.set_title("Country-year absolute error difference")

fig.colorbar(
    image, ax=ax,
    label="Ridge minus drift (pp)"
)

finish(fig, "04_country_year_heatmap.png")

# Figure 5: country-level geographic performance.

fig, ax = plt.subplots(figsize=(10, 7))

data = country[
    (country.design == "loco")
    & country.method.isin(["ridge", "drift"])
].pivot(
    index="iso3",
    columns="method",
    values="mae"
)

data.plot.barh(ax=ax)

ax.set_title("Performance in countries excluded from training")
ax.set_xlabel("MAE (percentage points)")
ax.set_ylabel("Country")

finish(fig, "05_country_generalisation.png")

# Figure 6: parameter stability.

fig, ax = plt.subplots(figsize=(10, 5))

fold_table = pd.DataFrame(folds)

data = fold_table[
    fold_table.design == "rolling"
]

ax.plot(
    data.year,
    data.selected_alpha,
    marker="o"
)

ax.set_yscale("log")
ax.set_xlabel("Outer evaluation year")
ax.set_ylabel("Selected ridge alpha")
ax.set_title("Nested temporal parameter selection")
ax.grid(alpha=0.2)

finish(fig, "06_parameter_stability.png")

print("SIX SCIENTIFIC FIGURES GENERATED")

print("\n=== FINAL RESEARCH INTEGRITY ===")

for entry in manifest:

    assert sha256(
        snapshot / entry["file"]
    ) == entry["sha256"]

rolling = overall[
    overall.design == "rolling"
]

loco = overall[
    overall.design == "loco"
]

primary = boot[
    boot.contrast == "ridge_minus_drift"
]

summary = {
    "release": "R7c",
    "status": "COMPUTATIONAL_EXECUTION_COMPLETE",
    "source_integrity": "PASS",
    "lag_reconciliation": "PASS",
    "metric_reconstruction": "PASS",
    "snapshot_preservation": "PASS",
    "rolling_windows": len(YEARS),
    "geographic_folds": int(
        (fold_table.design == "loco").sum()
    ),
    "prediction_records": len(pred),
    "bootstrap_iterations_per_interval": B,
    "bootstrap_intervals": len(boot),
    "figures": len(list(figures.glob("*.png"))),
    "rolling_best_mae_method": str(
        rolling.loc[rolling.mae.idxmin(), "method"]
    ),
    "loco_best_mae_method": str(
        loco.loc[loco.mae.idxmin(), "method"]
    ),
    "primary_uncertainty_results": json.loads(
        primary.to_json(orient="records")
    ),
    "elapsed_seconds": round(
        time.perf_counter() - started, 2
    ),
    "independent_external_validation": False,
    "external_study_replication": False,
    "publication_authorized": False
}

save_json("research_summary.json", summary)

inventory = []

for path in sorted(out.rglob("*")):

    if path.is_file():

        inventory.append({
            "file": path.relative_to(out).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": sha256(path)
        })

save_json("output_manifest.json", inventory)

for entry in inventory:

    assert sha256(
        out / entry["file"]
    ) == entry["sha256"]

print(json.dumps(summary, indent=2))

print("\nR7C COMPUTATIONAL EXECUTION: PASS")
print("RESULTS DIRECTORY:", out)

