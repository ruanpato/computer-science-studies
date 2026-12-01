"""Data: the Airfoil Self-Noise dataset, fetched into data/ by tools/fetch_dataset.py, two invented ones, a
seeded split and the feature scalers."""

import hashlib
import io
import zipfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass(frozen=True)
class Dataset:
    name: str
    X: np.ndarray
    y: np.ndarray
    feature_names: list[str]
    target_name: str
    about: str


class MissingDatasetError(FileNotFoundError):
    """The file of a public dataset is not in data/; the message says how to fetch it."""


# The zip that tools/fetch_dataset.py saves for the entry airfoil-self-noise of datasets.toml, and the
# data file inside it, with their SHA-256.
AIRFOIL_ZIP = "airfoil-self-noise/airfoil-self-noise.zip"
AIRFOIL_ZIP_SHA256 = "5c7767ba53ad827d3f48ba1eb9434117f4892df8f10bc4c99e118a9e8a7ae07c"
AIRFOIL_DAT = "airfoil_self_noise.dat"
AIRFOIL_DAT_SHA256 = "74c75fd71783f1e6b71f8a622b993dc592897a97cd689c5090a07147a1b097b3"
FETCH_HINT = (
    "fetch it from the root of the repository with "
    "'uv run tools/fetch_dataset.py airfoil-self-noise' (60 KB from the UCI Machine Learning "
    "Repository, CC BY 4.0)"
)


def repository_root(start: Path | None = None) -> Path:
    """The nearest folder above this file that holds datasets.toml, the root of the repository."""
    here = (start or Path(__file__)).resolve()
    for folder in [here, *here.parents]:
        if (folder / "datasets.toml").is_file():
            return folder
    raise MissingDatasetError(
        "datasets.toml was not found above this work, so the data/ folder of the repository is unknown"
    )


def airfoil(data_dir: Path | None = None) -> Dataset:
    """1503 wind-tunnel measurements of airfoil blade sections; the target is the sound pressure in dB."""
    folder = data_dir if data_dir is not None else repository_root() / "data"
    path = folder / AIRFOIL_ZIP
    if not path.is_file():
        raise MissingDatasetError(f"Airfoil Self-Noise is not in {path}; {FETCH_HINT}.")
    packed = path.read_bytes()
    if hashlib.sha256(packed).hexdigest() != AIRFOIL_ZIP_SHA256:
        raise MissingDatasetError(
            f"{path} has another SHA-256 than the one in datasets.toml; fetch it again with --force"
        )
    raw = zipfile.ZipFile(io.BytesIO(packed)).read(AIRFOIL_DAT)
    if hashlib.sha256(raw).hexdigest() != AIRFOIL_DAT_SHA256:
        raise MissingDatasetError(
            f"{AIRFOIL_DAT} inside {path} is not the file this work was written for"
        )
    table = np.loadtxt(io.StringIO(raw.decode("ascii")))
    return Dataset(
        "airfoil",
        table[:, :5],
        table[:, 5],
        [
            "frequency (Hz)",
            "angle of attack (deg)",
            "chord length (m)",
            "velocity (m/s)",
            "suction thickness (m)",
        ],
        "sound pressure (dB)",
        "Airfoil Self-Noise, UCI, CC BY 4.0: 1503 samples, 5 features",
    )


def ice_cream(n: int = 200, seed: int = 5) -> Dataset:
    """Invented: the cones the Gelato Galactico cart sells on the beach of Vila Sossego in a day.

    More cones on hot and sunny days, fewer when a cone costs more or the cart stands far from the water;
    the seagulls on the sand change nothing, and lasso should find that out.
    """
    rng = np.random.default_rng(seed)
    celsius = rng.uniform(14.0, 38.0, n)
    sun = np.clip(rng.normal(7.0, 2.5, n), 0.0, 13.0)
    price = rng.uniform(2.0, 6.0, n)
    distance = rng.uniform(5.0, 400.0, n)
    gulls = rng.poisson(12.0, n).astype(float)
    X = np.column_stack([celsius, sun, price, distance, gulls])
    true = np.array([6.5, 3.0, -12.0, -0.05, 0.0])
    y = 40.0 + X @ true + rng.normal(0.0, 15.0, n)
    return Dataset(
        "ice-cream",
        X,
        y,
        [
            "temperature (C)",
            "hours of sun",
            "price of a cone",
            "metres from the water",
            "seagulls on the sand",
        ],
        "cones sold",
        "invented: 200 days of the Gelato Galactico cart, 5 features, one of them useless",
    )


# The weights that make a pumpkin heavy at the Vila Sossego fair; the other eight features do nothing.
PUMPKIN_FEATURES = [
    "litres of water",
    "millimetres of rain",
    "kilograms of compost",
    "days on the vine",
    "songs sung to it",
    "gnomes in the patch",
    "full moons seen",
    "letters in its name",
    "neighbour's envy (0-10)",
    "photos taken",
    "times it was talked to",
    "ribbons on the fence",
]
PUMPKIN_TRUE = np.array([0.08, 0.03, 0.9, 0.35, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])


def pumpkin_fair(n: int = 120, seed: int = 13) -> Dataset:
    """Invented: the weight of 120 pumpkins at the Vila Sossego fair, from twelve measurements.

    Four matter: water, rain, compost and days on the vine add weight, and the rain follows the water given
    (the two are correlated), so the two share their signal. The other eight are folklore.
    """
    rng = np.random.default_rng(seed)
    water = rng.uniform(100.0, 600.0, n)
    rain = 0.6 * water + rng.normal(0.0, 40.0, n)
    compost = rng.uniform(5.0, 40.0, n)
    days = rng.uniform(80.0, 140.0, n)
    folklore = np.column_stack(
        [
            rng.poisson(6.0, n),
            rng.integers(0, 5, n),
            rng.integers(2, 5, n),
            rng.integers(3, 12, n),
            rng.uniform(0.0, 10.0, n),
            rng.poisson(15.0, n),
            rng.poisson(30.0, n),
            rng.integers(0, 4, n),
        ]
    ).astype(float)
    X = np.column_stack([water, rain, compost, days, folklore])
    y = -30.0 + X @ PUMPKIN_TRUE + rng.normal(0.0, 6.0, n)
    return Dataset(
        "pumpkin-fair",
        X,
        y,
        list(PUMPKIN_FEATURES),
        "weight (kg)",
        "invented: 120 pumpkins of the Vila Sossego fair, 12 features, 4 of them real",
    )


DATASETS = {"ice-cream": ice_cream, "pumpkin-fair": pumpkin_fair, "airfoil": airfoil}


def load(name: str) -> Dataset:
    if name not in DATASETS:
        raise ValueError(
            f"unknown dataset {name!r}; choose one of {', '.join(DATASETS)}"
        )
    return DATASETS[name]()


def split(n: int, train: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Shuffled indices with the seed, cut into a training part of `train` of the rows and a test part."""
    order = np.random.default_rng(seed).permutation(n)
    cut = round(train * n)
    return np.sort(order[:cut]), np.sort(order[cut:])


@dataclass
class Scaler:
    """x -> (x - shift) / scale, with the shift and scale learnt on the training data.

    "standard": the mean and the standard deviation; "min-max": the minimum and the range; "none": 0 and 1.
    A constant feature keeps scale 1.
    """

    kind: str = "standard"
    shift_: np.ndarray | None = None
    scale_: np.ndarray | None = None

    def fit(self, X: np.ndarray) -> "Scaler":
        if self.kind == "standard":
            shift, scale = X.mean(axis=0), X.std(axis=0)
        elif self.kind == "min-max":
            shift, scale = X.min(axis=0), np.ptp(X, axis=0)
        elif self.kind == "none":
            shift, scale = np.zeros(X.shape[1]), np.ones(X.shape[1])
        else:
            raise ValueError(
                f'the scaling must be "standard", "min-max" or "none", not "{self.kind}"'
            )
        self.shift_, self.scale_ = shift, np.where(scale > 0, scale, 1.0)
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        return (X - self.shift_) / self.scale_
