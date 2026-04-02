class CreateDownloadRuns < ActiveRecord::Migration[7.2]
  def change
    create_table :download_runs do |t|
      t.string :channel, null: false
      t.string :status, null: false, default: "pending"
      t.text :log
      t.text :error_message
      t.datetime :started_at
      t.datetime :finished_at

      t.timestamps
    end
  end
end
