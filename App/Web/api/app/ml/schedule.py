"""Run scheduled and manual training independently of API workers."""
import os
from datetime import time, timedelta, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

import joblib
import sklearn
from flask import current_app

from app.extensions import db
from app.ml.dataset_binding import dataset_digest
from app.ml.dataset_columns import LABEL_KEYS, column_index
from app.ml.inference import file_sha256
from app.ml.quality import unsupported_classes_error
from app.ml.store import lock_model_changes
from app.ml.training import TrainingError, train
from app.models import (
    Dataset, DatasetRow, DatasetState, MLRun, PredictionReport, TrainingSchedule, now,
)

JAKARTA = timezone(timedelta(hours=7))
DEFAULT_TIME = time(2, 0)
SCHEDULER_LOCK = 14582546


def pending_dataset(dataset):
    """True when no run covers the current version of the active dataset.

    A report synchronised into the dataset changes its digest, so the dataset
    becomes pending again and the schedule or the manual button retrains it.
    Runs recorded before digests were stored still match on the id alone.
    """
    if dataset is None:
        return False
    return not db.session.scalar(
        db.select(db.exists().where(
            MLRun.dataset_id == dataset.id,
            db.or_(
                MLRun.dataset_sha256 == dataset_digest(dataset),
                MLRun.dataset_sha256.is_(None),
            ),
            db.or_(
                MLRun.artifact_path.is_not(None),
                MLRun.provenance["failure_reason"].astext == "unsupported_classes",
            ),
            MLRun.provenance["dataset_filename"].astext.is_not(None),
        ))
    )


def schedule_view(schedule, dataset):
    queued = schedule is not None and schedule.requested_dataset_id is not None
    pending = pending_dataset(dataset)
    last_status = schedule.last_status if schedule else None
    last_message = schedule.last_message if schedule else None
    if pending and last_status == "quality_failed":
        last_status = last_message = None
    return {
        "enabled": schedule.enabled if schedule else False,
        "time": (schedule.time if schedule else DEFAULT_TIME).isoformat(timespec="minutes"),
        "timezone": "Asia/Jakarta",
        "dataset": dataset.public() if dataset else None,
        "pending_dataset": pending,
        "last_started_at": schedule.last_started_at.isoformat() if schedule and schedule.last_started_at and not queued else None,
        "last_date": schedule.last_date.isoformat() if schedule and schedule.last_date else None,
        "last_status": "queued" if queued else last_status,
        "last_message": (
            "Permintaan training menunggu scheduler." if queued else
            last_message
        ),
    }


def read_snapshot(requested_dataset_id):
    state = db.session.scalar(
        db.select(DatasetState).where(DatasetState.id == 1).with_for_update(read=True)
    )
    dataset = db.session.get(Dataset, state.active_id) if state and state.active_id else None
    if requested_dataset_id and (dataset is None or dataset.id != requested_dataset_id):
        raise TrainingError("Dataset aktif telah diganti sebelum training dimulai. Ajukan training untuk dataset terbaru.")
    if not pending_dataset(dataset):
        return None
    url = column_index(dataset.columns, {"url"})
    label = column_index(dataset.columns, LABEL_KEYS)
    if url is None or label is None:
        raise TrainingError("CSV harus memiliki satu kolom url dan satu kolom label, category, class, atau type.")
    rows = db.session.execute(
        db.select(DatasetRow.values[url].astext, DatasetRow.values[label].astext)
        .where(DatasetRow.dataset_id == dataset.id)
        .order_by(DatasetRow.row_number)
    ).all()
    # Corrections an admin approved always reach the training partition.
    reported = frozenset(db.session.scalars(
        db.select(PredictionReport.url).where(PredictionReport.dataset_synced.is_(True))
    ))
    return dataset.id, dataset_digest(dataset), dataset.filename, rows, reported


def publish(dataset_id, digest, filename, rows, reported=frozenset()):
    pipeline, payload = train(rows, reported)
    issue = unsupported_classes_error(payload["classes"])
    state = db.session.scalar(
        db.select(DatasetState).where(DatasetState.id == 1).with_for_update(read=True)
    )
    dataset = db.session.get(Dataset, state.active_id) if state and state.active_id else None
    if dataset_digest(dataset) != digest:
        raise TrainingError("Dataset berubah saat training. Coba lagi dengan dataset aktif.")
    lock_model_changes()
    if not pending_dataset(dataset):
        raise TrainingError("Dataset ini sudah memiliki hasil training.")
    payload["provenance"].update(dataset_filename=filename, source_row_count=len(rows))
    if issue:
        payload["status"] = "quality_failed"
        payload["provenance"]["failure_reason"] = "unsupported_classes"
        db.session.add(MLRun(**payload, dataset_id=dataset_id, dataset_sha256=digest))
        return "quality_failed", issue

    root = Path(current_app.config["PRIVATE_STORAGE"])
    relative = Path("models", f"{payload['id']}.joblib")
    # Stage, reload, and verify before changing any inference metadata.
    with NamedTemporaryFile(dir=root / "models") as staged:
        joblib.dump(pipeline, staged.name, compress=3)
        candidate = joblib.load(staged.name)
        probe = next(iter(pipeline.named_steps["tfidf"].vocabulary_))
        if candidate.predict([probe]).tolist() != pipeline.predict([probe]).tolist():
            raise TrainingError("Verifikasi pipeline model baru gagal.")
        checksum = file_sha256(Path(staged.name))

        # Preserve the temporary filename for NamedTemporaryFile cleanup.
        os.link(staged.name, root / relative)

    payload["status"] = "awaiting_review"
    run = MLRun(
        **payload, dataset_id=dataset_id, dataset_sha256=digest,
        artifact_path=relative.as_posix(), artifact_sha256=checksum,
        artifact_sklearn_version=sklearn.__version__,
    )
    db.session.add(run)
    return "awaiting_review", "Training selesai. Buka riwayat model untuk menyetujui kandidat."


def run_due(when=None):
    local = (when or now()).astimezone(JAKARTA)
    # This connection holds only the scheduler lock, never a training transaction.
    with db.engine.connect().execution_options(isolation_level="AUTOCOMMIT") as lock:
        if not lock.scalar(db.text("SELECT pg_try_advisory_lock(:key)"), {"key": SCHEDULER_LOCK}):
            return
        try:
            check_schedule(local)
        finally:
            try:
                db.session.rollback()
            finally:
                try:
                    lock.execute(db.text("SELECT pg_advisory_unlock(:key)"), {"key": SCHEDULER_LOCK})
                except Exception:
                    lock.invalidate()
                    raise


def check_schedule(local):
    schedule = db.session.get(TrainingSchedule, 1, with_for_update=True)
    if not schedule:
        return
    if schedule.last_status == "running":
        schedule.last_status = "failed"
        schedule.last_message = "Training terhenti sebelum aktivasi model."
    requested_dataset_id = schedule.requested_dataset_id
    scheduled = (
        schedule.enabled
        and schedule.last_date != local.date()
        and local.time().replace(second=0, microsecond=0) == schedule.time
    )
    if not requested_dataset_id and not scheduled:
        db.session.commit()
        return

    if scheduled:
        schedule.last_date = local.date()
    schedule.requested_dataset_id = None
    schedule.last_status = "running"
    schedule.last_message = None
    schedule.last_started_at = now()
    db.session.commit()

    try:
        snapshot = read_snapshot(requested_dataset_id)
        db.session.commit()
        if snapshot:
            status, message = publish(*snapshot)
        else:
            status, message = "skipped", "Dataset aktif belum berubah sejak training terakhir."
    except TrainingError as exc:
        db.session.rollback()
        status, message = "failed", str(exc)
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Model training failed")
        status, message = "failed", "Training gagal. Model sebelumnya tetap tersedia jika sudah terpasang."

    schedule = db.session.get(TrainingSchedule, 1, with_for_update=True)
    schedule.last_status, schedule.last_message = status, message
    db.session.commit()
