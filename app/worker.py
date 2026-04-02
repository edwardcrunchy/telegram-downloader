from __future__ import annotations

import os
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from app.extensions import db
from app.models import DownloadRun

_executor: ThreadPoolExecutor | None = None
_log_lock = threading.Lock()
_ROOT = Path(__file__).resolve().parent.parent


def _executor_singleton() -> ThreadPoolExecutor:
    global _executor
    if _executor is None:
        _executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="tg_dl")
    return _executor


def enqueue_download(app, run_id: int) -> None:
    def task() -> None:
        with app.app_context():
            script = _ROOT / "scripts" / "telegram_download.py"
            run = db.session.get(DownloadRun, run_id)
            if run is None:
                return

            run.status = "running"
            run.started_at = datetime.now(timezone.utc)
            run.log = ""
            run.error_message = None
            db.session.commit()

            env = dict(**os.environ)
            env.setdefault(
                "TELEGRAM_SESSION_PATH",
                str(_ROOT / "storage" / "telegram" / "session"),
            )
            env.setdefault(
                "TELEGRAM_DOWNLOAD_DIR",
                str(_ROOT / "storage" / "downloads"),
            )

            try:
                proc = subprocess.Popen(
                    [sys.executable, str(script), run.channel],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1,
                    env=env,
                )
                if proc.stdout is None:
                    raise RuntimeError("subprocess stdout not available")
                for line in proc.stdout:
                    with _log_lock:
                        r = db.session.get(DownloadRun, run_id)
                        if r is not None:
                            r.log = (r.log or "") + line
                            db.session.commit()
                code = proc.wait()
                r = db.session.get(DownloadRun, run_id)
                if r is not None:
                    r.finished_at = datetime.now(timezone.utc)
                    if code == 0:
                        r.status = "succeeded"
                    else:
                        r.status = "failed"
                        r.error_message = f"Python exited with status {code}"
                    db.session.commit()
            except Exception as exc:  # noqa: BLE001
                r = db.session.get(DownloadRun, run_id)
                if r is not None:
                    r.status = "failed"
                    r.finished_at = datetime.now(timezone.utc)
                    r.error_message = str(exc)
                    r.log = (r.log or "") + f"\n{type(exc).__name__}: {exc}"
                    db.session.commit()

    _executor_singleton().submit(task)
