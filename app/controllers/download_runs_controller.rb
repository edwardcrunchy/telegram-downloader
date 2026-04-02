class DownloadRunsController < ApplicationController
  def index
    @download_runs = DownloadRun.order(created_at: :desc).limit(50)
    @download_run = DownloadRun.new
  end

  def show
    @download_run = DownloadRun.find(params[:id])
  end

  def create
    @download_run = DownloadRun.new(download_run_params)
    if @download_run.save
      TelegramDownloadJob.perform_later(@download_run.id)
      redirect_to @download_run, notice: "Download started."
    else
      @download_runs = DownloadRun.order(created_at: :desc).limit(50)
      render :index, status: :unprocessable_entity
    end
  end

  private

  def download_run_params
    params.require(:download_run).permit(:channel)
  end
end