from collections import defaultdict, deque
from typing import Any


def _clip(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def _percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(p * len(ordered))))
    return ordered[idx]


def blendshapes_to_dict(
    blendshapes: list[dict[str, Any]] | dict[str, float] | None,
) -> dict[str, float]:
    """
    Normalizuje wejściowe blendshapes do słownika {nazwa_miesnia: wartosc}.
    Obsługuje zarówno listę z calibration-recorder.js [{'categoryName': ..., 'score': ...}],
    jak i gotowy słownik.
    """
    if not blendshapes:
        return {}
    if isinstance(blendshapes, dict):
        return {str(k): float(v) for k, v in blendshapes.items()}
    return {
        item["categoryName"]: float(item["score"])
        for item in blendshapes
        if "categoryName" in item and "score" in item
    }


def evaluate_frame_quality(
    has_face: bool,
    head_matrix: list[float] | None = None,
    max_rotation: float = 0.45,
) -> str:
    """
    Ocenia jakość klatki na podstawie widoczności twarzy oraz macierzy transformacji 4x4 z MediaPipe.
    Zwraca: 'CAMERA_OK', 'NO_FACE' lub 'HEAD_ROTATED'.
    """
    if not has_face:
        return "NO_FACE"

    if head_matrix and len(head_matrix) >= 11:
        # W macierzy 4x4 MediaPipe (column-major) elementy [8] i [9] odpowiadają za obrót głowy (yaw i pitch)
        yaw_sin = abs(float(head_matrix[8]))
        pitch_sin = abs(float(head_matrix[9]))
        if yaw_sin > max_rotation or pitch_sin > max_rotation:
            return "HEAD_ROTATED"

    return "CAMERA_OK"


def build_calibration_profile(samples: list[dict[str, Any]]) -> dict[str, dict[str, float]]:
    """
    Buduje indywidualny profil mimiczny uczestnika na podstawie surowych próbek 15 Hz
    z fazy 'expression_calibration' zapisanych w tabeli calibration_data.
    """
    expr_samples = [
        s for s in samples if s.get("phase") == "expression_calibration"
    ]
    if not expr_samples:
        return {}

    neutral_values: dict[str, list[float]] = defaultdict(list)
    all_values: dict[str, list[float]] = defaultdict(list)

    for sample in expr_samples:
        raw_bs = blendshapes_to_dict(sample.get("raw", {}).get("blendshapes"))
        if not raw_bs:
            continue

        is_valid = bool(sample.get("derived", {}).get("valid", False))
        prompt = sample.get("prompt")

        for name, score in raw_bs.items():
            if name == "_neutral":
                continue
            all_values[name].append(score)
            if prompt == "neutral" and is_valid:
                neutral_values[name].append(score)

    # Fallback: jeśli użytkownik miał za mało klatek 'valid' w kroku 'neutral', bierzemy wszystkie z kroku 'neutral'
    if not neutral_values:
        for sample in expr_samples:
            if sample.get("prompt") == "neutral":
                raw_bs = blendshapes_to_dict(sample.get("raw", {}).get("blendshapes"))
                for name, score in raw_bs.items():
                    if name != "_neutral":
                        neutral_values[name].append(score)

    profile: dict[str, dict[str, float]] = {}
    for name, vals in all_values.items():
        neut_list = neutral_values.get(name, vals)
        profile[name] = {
            "neutral": round(_percentile(neut_list, 0.50), 4),
            "min": round(_percentile(vals, 0.02), 4),
            "max": round(_percentile(vals, 0.98), 4),
        }

    return profile


def calibrate_blendshapes(
    raw_bs: dict[str, float],
    profile: dict[str, dict[str, float]],
    min_span: float = 0.20,
) -> dict[str, float]:
    """Odejmuje mimikę spoczynkową uczestnika i skaluje aktywność mięśni do zakresu [0.0, 1.0]."""
    calibrated: dict[str, float] = {}

    for name, raw_val in raw_bs.items():
        if name == "_neutral":
            continue

        stats = profile.get(name)
        if not stats:
            calibrated[name] = round(_clip(raw_val), 4)
            continue

        neutral = float(stats.get("neutral", 0.0))
        max_val = float(stats.get("max", 1.0))
        span = max(max_val - neutral, min_span)
        calibrated[name] = round(_clip((raw_val - neutral) / span), 4)

    return calibrated


def classify_emotions(cal: dict[str, float]) -> dict[str, float]:
    """Mapuje skalibrowane współczynniki mięśni (reguły FACS) na 7 podstawowych emocji."""
    g = lambda k: cal.get(k, 0.0)

    smile = (g("mouthSmileLeft") + g("mouthSmileRight")) / 2.0
    brow_down = (g("browDownLeft") + g("browDownRight")) / 2.0
    brow_outer_up = (g("browOuterUpLeft") + g("browOuterUpRight")) / 2.0
    brow_inner_up = g("browInnerUp")
    eye_wide = (g("eyeWideLeft") + g("eyeWideRight")) / 2.0
    eye_squint = (g("eyeSquintLeft") + g("eyeSquintRight")) / 2.0
    mouth_frown = (g("mouthFrownLeft") + g("mouthFrownRight")) / 2.0
    mouth_lower_down = (g("mouthLowerDownLeft") + g("mouthLowerDownRight")) / 2.0
    mouth_press = (g("mouthPressLeft") + g("mouthPressRight")) / 2.0
    mouth_upper_up = (g("mouthUpperUpLeft") + g("mouthUpperUpRight")) / 2.0
    nose_sneer = (g("noseSneerLeft") + g("noseSneerRight")) / 2.0
    mouth_stretch = (g("mouthStretchLeft") + g("mouthStretchRight")) / 2.0
    jaw_open = g("jawOpen")

    active = {
        "happy": round(_clip(smile * 0.85 + eye_squint * 0.15), 4),
        "surprised": round(
            _clip(
                brow_inner_up * 0.30
                + brow_outer_up * 0.25
                + jaw_open * 0.30
                + eye_wide * 0.15
            ),
            4,
        ),
        "angry": round(
            _clip(
                brow_down * 0.55 + mouth_press * 0.25 + eye_squint * 0.20 - smile * 0.5
            ),
            4,
        ),
        "sad": round(
            _clip(
                brow_inner_up * 0.45
                + mouth_frown * 0.30
                + mouth_lower_down * 0.25
                - smile * 0.5
            ),
            4,
        ),
        "disgusted": round(
            _clip(nose_sneer * 0.55 + mouth_upper_up * 0.45 - smile * 0.4),
            4,
        ),
        "fearful": round(
            _clip(
                brow_inner_up * 0.35
                + eye_wide * 0.35
                + mouth_stretch * 0.30
                - smile * 0.4
            ),
            4,
        ),
    }

    neutral = round(_clip(1.0 - max(active.values())), 4)
    return {"neutral": neutral, **active}


class EmotionBatchProcessor:
    """
    Przetwarza strumień klatek z badania:
    1. Weryfikuje jakość obrazu (twarz w kadrze, brak nadmiernego obrotu głowy).
    2. Kalibruje odczyty względem profilu spoczynkowego.
    3. Wygładza wyniki oknem czasowym (eliminacja mrugnięć i szumu kamery).
    """

    def __init__(
        self,
        profile: dict[str, dict[str, float]],
        smoothing_window: int = 5,
        neutral_threshold: float = 0.25,
    ):
        self.profile = profile
        self.history: deque[dict[str, float]] = deque(maxlen=smoothing_window)
        self.neutral_threshold = neutral_threshold

    def process_frame(
        self,
        blendshapes: list[dict[str, Any]] | dict[str, float] | None,
        has_face: bool = True,
        head_matrix: list[float] | None = None,
    ) -> dict[str, Any]:
        quality = evaluate_frame_quality(has_face=has_face, head_matrix=head_matrix)
        raw_dict = blendshapes_to_dict(blendshapes)

        if quality != "CAMERA_OK" or not raw_dict:
            return {
                "quality_status": quality,
                "dominant_emotion": "unknown",
                "emotions": None,
            }

        calibrated = calibrate_blendshapes(raw_dict, self.profile)
        instant = classify_emotions(calibrated)
        self.history.append(instant)

        smoothed = {
            emo: round(sum(f[emo] for f in self.history) / len(self.history), 4)
            for emo in instant
        }

        non_neutral = {k: v for k, v in smoothed.items() if k != "neutral"}
        best_emo = max(non_neutral, key=non_neutral.get)
        dominant = (
            best_emo if non_neutral[best_emo] >= self.neutral_threshold else "neutral"
        )

        return {
            "quality_status": quality,
            "dominant_emotion": dominant,
            "emotions": smoothed,
        }