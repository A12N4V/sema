from __future__ import annotations

import numpy as np
from fastapi import APIRouter, HTTPException

from app.core import spectral_ops, topomap as topomap_ops
from app.models.schemas import PSDRequest, BandPowerTopomapRequest
from app.services.session_manager import sessions

router = APIRouter(prefix="/api/sessions/{session_id}/spectral", tags=["spectral"])


def _get_session(session_id: str):
    try:
        return sessions.get(session_id)
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))


# Sync def: Welch PSD / topomap rendering are CPU-bound and MNE is not
# re-entrant on a Raw, so each runs in the threadpool under the session lock.
@router.post("/psd")
def psd(session_id: str, req: PSDRequest) -> dict:
    session = _get_session(session_id)
    try:
        with session.lock:
            return spectral_ops.compute_psd(session.raw, fmin=req.fmin, fmax=req.fmax, picks=req.channels)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.get("/band-power")
def band_power(session_id: str) -> dict:
    session = _get_session(session_id)
    try:
        with session.lock:
            return spectral_ops.compute_band_power(session.raw)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.post("/band-topomap")
def band_topomap(session_id: str, req: BandPowerTopomapRequest) -> dict:
    session = _get_session(session_id)
    if req.band not in spectral_ops.BANDS:
        raise HTTPException(status_code=400, detail=f"Unknown band {req.band!r}. Choose from {list(spectral_ops.BANDS)}")
    try:
        with session.lock:
            bp = spectral_ops.compute_band_power(session.raw)
            ch_names = req.channels or bp["channels"]
            idx = [bp["channels"].index(c) for c in ch_names]
            values = [bp["bands"][req.band][i] for i in idx]
            png_b64 = topomap_ops.band_power_topomap_png_b64(session.raw, values, ch_names)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    return {"band": req.band, "channels": ch_names, "png_base64": png_b64}


def _signal_steps(session) -> list:
    """Ledger entries on the current branch that changed the Raw's samples
    (epoching, TFR and source estimates read the Raw; they don't change it)."""
    from app.services.session_manager import _REPLAY_DISPATCH

    return [e for e in session.ledger.current_path()
            if e.op in _REPLAY_DISPATCH or e.seq in session._ica_checkpoints]


def _summary(freqs: np.ndarray, db: np.ndarray) -> dict:
    mean = db.mean(axis=0)
    return {"mean": mean.round(3).tolist(),
            "lo": np.percentile(db, 10, axis=0).round(3).tolist(),
            "hi": np.percentile(db, 90, axis=0).round(3).tolist()}


@router.get("/psd-compare")
def psd_compare(session_id: str, seq: int | None = None, baseline: str = "previous",
                fmin: float = 0.5, fmax: float = 0.0) -> dict:
    """The spectrum before and after one processing step, for the before/after card.

    ``seq`` picks the step (default: the latest step that changed the signal).
    ``baseline`` is ``previous`` (the state the step was applied to) or
    ``original`` (the recording as loaded). Both states are rebuilt by replaying
    the ledger, so this works for any step on the branch, not just the last one.
    Channels are compared on the ones both states share (a dropped or
    interpolated channel must not skew the mean).
    """
    session = _get_session(session_id)
    try:
        with session.lock:
            steps = _signal_steps(session)
            step = next((e for e in steps if e.seq == seq), None) if seq else (steps[-1] if steps else None)
            if seq and step is None:
                raise HTTPException(status_code=404, detail=f"Step {seq} is not a signal step on this branch.")
            after_seq = step.seq if step else 0
            before_seq = 0 if (baseline == "original" or step is None) else step.parent
            key = (after_seq, before_seq, fmin, fmax)
            cache = session.__dict__.setdefault("_compare_cache", {})
            if key in cache:
                return cache[key]
            after = session.raw if after_seq == session.ledger.head else session.replay(after_seq)
            before = session.replay(before_seq)
            top = fmax or min(100.0, after.info["sfreq"] / 2 - 1, before.info["sfreq"] / 2 - 1)
            shared = [c for c in after.ch_names if c in set(before.ch_names)
                      and c not in after.info["bads"] and c not in before.info["bads"]]
            if not shared:
                raise HTTPException(status_code=422, detail="The two states share no good channels.")
            out = {}
            for name, raw in (("before", before), ("after", after)):
                p = spectral_ops.compute_psd(raw, fmin=fmin, fmax=top, picks=shared)
                out[name] = (np.asarray(p["freqs"]), np.asarray(p["psd_db"]))
            freqs = out["after"][0]
            b = out["before"][1]
            if b.shape[1] != freqs.size:  # resampled: put "before" on the "after" grid
                b = np.stack([np.interp(freqs, out["before"][0], row) for row in b])
            a = out["after"][1]
            bands = {name: round(float((a[:, (freqs >= lo) & (freqs < hi)].mean() - b[:, (freqs >= lo) & (freqs < hi)].mean())), 2)
                     for name, (lo, hi) in spectral_ops.BANDS.items() if ((freqs >= lo) & (freqs < hi)).any()}
            label = lambda s: "original recording" if s == 0 else session.ledger._by_seq(s).label  # noqa: E731
            res = {
                "freqs": freqs.round(3).tolist(),
                "before": _summary(freqs, b), "after": _summary(freqs, a),
                "before_label": label(before_seq), "after_label": label(after_seq),
                "step": step.to_dict() if step else None,
                "steps": [{"seq": e.seq, "label": e.label} for e in steps],
                "band_change_db": bands,
                "n_channels": len(shared),
            }
            cache[key] = res
            return res
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))
