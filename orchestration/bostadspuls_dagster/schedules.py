"""Dagster schedules for the bostadspuls pipeline."""

from dagster import AssetSelection, ScheduleDefinition, define_asset_job

refresh_job = define_asset_job(
    name="refresh_job",
    selection=AssetSelection.all(),
)

weekly_schedule = ScheduleDefinition(
    name="weekly_refresh",
    cron_schedule="0 6 * * 1",
    job=refresh_job,
    execution_timezone="Europe/Stockholm",
)
