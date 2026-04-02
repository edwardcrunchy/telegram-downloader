from __future__ import annotations

from flask import Blueprint, current_app, flash, redirect, render_template, url_for

from app.extensions import db
from app.forms import DownloadRunForm
from app.models import DownloadRun
from app.worker import enqueue_download

bp = Blueprint("runs", __name__)


@bp.get("/")
def index():
    form = DownloadRunForm()
    runs = (
        DownloadRun.query.order_by(DownloadRun.created_at.desc()).limit(50).all()
    )
    return render_template("index.html", form=form, download_runs=runs)


@bp.post("/runs")
def create_run():
    form = DownloadRunForm()
    if form.validate_on_submit():
        run = DownloadRun(channel=form.channel.data.strip(), status="pending")
        db.session.add(run)
        db.session.commit()
        enqueue_download(current_app._get_current_object(), run.id)
        flash("Download started.")
        return redirect(url_for("runs.show_run", run_id=run.id))

    runs = (
        DownloadRun.query.order_by(DownloadRun.created_at.desc()).limit(50).all()
    )
    return render_template("index.html", form=form, download_runs=runs), 422


@bp.get("/runs/<int:run_id>")
def show_run(run_id: int):
    run = DownloadRun.query.get_or_404(run_id)
    return render_template("show.html", download_run=run)
