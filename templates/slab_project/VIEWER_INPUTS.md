# The 3D view of your own slab, the input tables

Step 7 draws your slab, your fibers and the strain of step 4 in 3D. The strain comes from the service. The
geometry comes from you, in four small tables in `viewer3d_inputs/`. The tables ship empty, with their column
names only. No value has a default. Step 7 stops and names every table or value that is still empty.

Say to Claude: `Fill the tables of viewer3d_inputs for my slab and ask me for each value, one at a time.`

Claude asks for each value and writes only what you typed. Claude never invents a slab outline, a thickness,
a grid position or a fiber depth. A value read from an answer of step 2 is shown to you first and written only
after you confirm it.

## Units and frame

- Lengths in the tables are in metres. The answers of step 2 give plan positions in millimetres, divide by 1000.
- X and Y are positions in plan, in one frame for the whole slab, for example the grid frame of the drawing.
- Z is the height above the bottom face of the slab. A fiber depth in the settings is in millimetres below the
  top face. Z = thickness_m - depth / 1000.

## slabs.csv, one row per slab

| Column | What it is | Unit | Where it comes from |
|---|---|---|---|
| `slab` | A short name of the slab, used again in `segments.csv` | text | You choose it |
| `thickness_m` | The slab thickness | m | The structural drawing, or the as-built survey |
| `outline` | The corners of the slab in plan, as `x y; x y; x y; ...`, three corners or more | m | The drawing, or the as-built survey of the slab edges |
| `where_from` | The document each value was taken from, shown on the page | text | You, for example the drawing number |

## segments.csv, one row per straight run of a fiber

A fiber is drawn as a chain of straight runs. A run starts and ends at a known sensor length and a known
position on the slab. A turn from the bottom layer to the top layer is a run of its own.

| Column | What it is | Unit | Where it comes from |
|---|---|---|---|
| `slab` | The slab of the run, a name of `slabs.csv` | text | `slabs.csv` |
| `cable` | The name of the fiber, used again in `records.csv` | text | You choose it, for example the name on the Luna channel |
| `seq` | The order of the run along the fiber, 1 for the first | whole number | Counted along the fiber |
| `from_label`, `to_label` | The names of the two ends, for example the named gages C2 and C20 | text | The Luna header, the answer of step 1 |
| `s0_m`, `s1_m` | The sensor length at the start and at the end of the run, `s1_m` not smaller than `s0_m` | m | The Luna header, or `start_sensor_length_m` and `end_sensor_length_m` of the step 2 answer |
| `X0_site_m`, `Y0_site_m` | The plan position of the start | m | The installation drawing or the as-built survey, or `from_x_mm`, `from_y_mm` of the step 2 answer divided by 1000 |
| `Z0_m` | The height of the start above the bottom face | m | The fiber depth of the drawing or the survey, turned into a height as above |
| `X1_site_m`, `Y1_site_m`, `Z1_m` | The same for the end of the run | m | As for the start |
| `run` | `turn` for a run from one layer to the other, left empty otherwise | text | The installation drawing |
| `where_from` | The document the positions were taken from | text | You |

## grid.csv, optional, one row per grid line

| Column | What it is | Unit | Where it comes from |
|---|---|---|---|
| `axis` | `x` for a line at a fixed x, `y` for a line at a fixed y | text | The drawing |
| `name` | The grid name, for example 3 or C | text | The drawing |
| `pos_m` | The position of the line | m | The drawing |
| `kind` | `column` or `row`, used in the axis card of the page | text | The drawing |
| `where_from` | The document | text | You |

Leave `grid.csv` with its column names only when the slab has no grid. The page then draws no grid lines.

## records.csv, which fiber of step 4 is which cable

| Column | What it is | Unit | Where it comes from |
|---|---|---|---|
| `cable` | A cable name of `segments.csv` | text | `segments.csv` |
| `face` | `bottom` or `top`, the fiber of the step 4 answer drawn on this cable | text | The settings of step 4 |

The strain itself is not typed. Step 7 reads `results/<settings name>/step4_pair.json`, the raw and the clean
strain the service returned. It turns the positions of step 4 back into sensor length with the `line` settings,
and checks every placed reading of step 4 against it before it draws.

## Not needed in this kit

The 3D viewer of the full DFOS skill also reads an `aliases.csv`, which names a cable from the sensor name inside
a raw Luna file. Here the cable is named directly in `records.csv`, and no raw Luna file is read by step 7.

## Run it

```
python step7_view_3d.py my_settings.json
```

The page is `results/my_settings/viewer3d/index.html`. Open it with a double click. It works offline.
The invented demo slab, to see the page before the tables are filled.

```
python step7_view_3d.py my_settings.json --demo
```
