class DownloadRun < ApplicationRecord
  STATUSES = %w[pending running succeeded failed].freeze

  validates :channel, presence: true
  validates :status, inclusion: { in: STATUSES }

  def append_log!(chunk)
    return if chunk.blank?

    current = log.to_s
    update!(log: current + chunk)
  end
end
