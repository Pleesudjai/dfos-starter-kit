# Jelgava 3, test point i3, sample files

Real field records of the Jelgava 3 field slab test, test point i3, recorded on 31 July 2026 with a Luna
ODiSI 6104. The files are placed here for the session of 9 December 2026. They are measured data, not the
synthetic sample of `templates/slab_project/sample/`. Every result made from them is draft, preview only, not
for design.

## strain/

| File | What it is |
|---|---|
| `i3_ch1_top_every100th_scan.tsv` | Channel 1, top fiber, sensor `J3T F20 (90m)`, tare `Before loaing TOP` as typed in the record. |
| `i3_ch2_bottom_every100th_scan.tsv` | Channel 2, bottom fiber, sensor `Black_100m_S1_2`, tare `Before loading BOT`. |
| `i3_ch1_top_header_only.tsv` | The first 34 lines of the channel 1 record, the Luna header, the gage and segment names, the tare row and the x-axis row. |
| `i3_ch2_bottom_header_only.tsv` | The same 34 lines of the channel 2 record. |

The two records on the instrument hold 3759 scans (channel 1) and 3755 scans (channel 2) at 2.5 Hz per
channel, from 15:00:47 to 16:43:50, and each is close to 700 MB. A file of that size cannot be stored here.
The header is kept whole, and every 100th scan is kept, 38 scans per channel. No strain value, no position and
no name is altered. The gage pitch is 2.6 mm, the strain unit is microstrain, and the x-axis is the sensor
length in metres. The names of the grid nodes and of the marked cracks are in the row `Gage/Segment Name`.

## map/

| File | What it is |
|---|---|
| `Jelgava_FST_SOI_cable_test_points_2026-07-16_v6.pdf` | The cable and test point plan, version 6 of 16 July 2026, 36 sheets. |
| `cable_route_test.csv` | One row per fiber route, with its face, its panel, the test point it belongs to and its length. The four rows of i3 are `bottom_s3l_03`, `bottom_s3r_17`, `top_s5l_15` and `top_s5r_23`. |
| `cable_routes.csv`, `cable_vertices.csv` | The routes and their corner points in the slab frame, in millimetres, origin at grid A and row 1, grid pitch 500 mm. |
| `cable_labels.csv` | The positions of the test point labels in the same frame. |
| `cable_calibration.csv` | The scale check of each drawing panel. |

The five tables were read from the vector layers of the plan by a program of the group on 1 November 2026.
They are a draft. The order of the named nodes along each fiber is not yet tied to the routes, and the direction
of the two bottom panels is not confirmed.

## Use with the kit

The step programs of `templates/slab_project/` were tested on the synthetic sample only. They have not been
run on these files. The record of i3 holds two channels, one fiber per face, while the synthetic sample holds
both faces on one fiber. The settings file therefore needs the values of this test, which are not in this folder
and are not assumed here.
