-- Unity Catalog METRIC VIEW over KNAQ monthly equipment usage.
-- Created + validated on the FEVM dev workspace 2026-07-23 (sound_transit_dev).
-- Metric logic (dimensions + measures) lives here in UC — the single source of truth.
-- Query with MEASURE(), e.g.:
--   SELECT `Equipment Type`, MEASURE(`Total Trips`) FROM <cat>.curated_knaq.mv_equipment_usage GROUP BY `Equipment Type`;
--
-- NOTE: metric views require DBR 16.4+ (17.3+ recommended). Catalog is hardcoded to
-- sound_transit_dev here for the demo; parameterize per env if promoted.
CREATE OR REPLACE VIEW sound_transit_dev.curated_knaq.mv_equipment_usage WITH METRICS LANGUAGE YAML AS
$$
version: 1.1
comment: "KNAQ equipment usage KPIs (elevators/escalators) for Sound Transit"
source: sound_transit_dev.curated_knaq.knaq_equipment_usage_monthly

filter: source.record_count > 0

dimensions:
  - name: Building
    expr: building
    comment: "Station / building"
  - name: Equipment Type
    expr: equipment_type
    comment: "Elevator, Escalator, etc."
  - name: Department
    expr: department
    comment: "Maintenance department"
  - name: Usage Month
    expr: DATE_TRUNC('MONTH', source.start_date)
    comment: "Month of usage window"

measures:
  - name: Total Trips
    expr: SUM(source.sum_trips)
    comment: "Total trips across records"
  - name: Avg Utilization
    expr: AVG(source.utilization)
    comment: "Average utilization ratio"
  - name: Total Motor Starts
    expr: SUM(source.sum_motor_starts)
    comment: "Total motor starts"
  - name: Device Count
    expr: COUNT(DISTINCT source.device_id)
    comment: "Distinct devices"
$$;
