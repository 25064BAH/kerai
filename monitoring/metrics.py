"""Mesures réelles de chaque réponse, affichées dans le terminal."""
import logging

log = logging.getLogger("kerai.metrics")


def record(model: str, first: float | None, total: float, data: dict) -> None:
    sec = lambda key: (data.get(key) or 0) / 1e9
    speed = data.get("eval_count", 0) / sec("eval_duration") if sec("eval_duration") else 0
    log.info(
        "modele=%s premier_mot=%.1fs total=%.1fs chargement=%.1fs lecture=%.1fs vitesse=%.1f tokens/s",
        model, first if first is not None else total, total,
        sec("load_duration"), sec("prompt_eval_duration"), speed,
    )
