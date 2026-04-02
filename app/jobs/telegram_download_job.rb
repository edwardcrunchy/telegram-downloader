require "open3"

class TelegramDownloadJob < ApplicationJob
  queue_as :default

  def perform(download_run_id)
    run = DownloadRun.find(download_run_id)
    run.update!(status: "running", started_at: Time.current, log: "", error_message: nil)

    env = telegram_env
    script = Rails.root.join("scripts", "telegram_download.py")
    channel = run.channel

    Open3.popen2e(env, "python3", script.to_s, channel) do |_stdin, stdout_err, wait_thr|
      stdout_err.each_line do |line|
        run.reload.append_log!(line)
      end
      code = wait_thr.value.exitstatus
      if code.zero?
        run.update!(status: "succeeded", finished_at: Time.current)
      else
        run.update!(
          status: "failed",
          finished_at: Time.current,
          error_message: "Python exited with status #{code}"
        )
      end
    end
  rescue StandardError => e
    run = DownloadRun.find_by(id: download_run_id)
    return unless run

    run.update!(
      status: "failed",
      finished_at: Time.current,
      error_message: e.message,
      log: "#{run.log}\n#{e.class}: #{e.full_message}"
    )
  end

  private

  def telegram_env
    {
      "TELEGRAM_API_ID" => ENV.fetch("TELEGRAM_API_ID", ""),
      "TELEGRAM_API_HASH" => ENV.fetch("TELEGRAM_API_HASH", ""),
      "TELEGRAM_SESSION_PATH" => ENV.fetch("TELEGRAM_SESSION_PATH", Rails.root.join("storage/telegram/session").to_s),
      "TELEGRAM_DOWNLOAD_DIR" => ENV.fetch("TELEGRAM_DOWNLOAD_DIR", Rails.root.join("storage/downloads").to_s)
    }
  end
end
