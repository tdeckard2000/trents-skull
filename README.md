# Trent's Skull

A life-size 3D model of my skull, built from a real CT scan. Used Claude Code to turn my CT scan slices into a printable 3D model.

**Tools:** Claude Code, Claude Duet

[**View the skull in 3D**](https://www.trentendeavors.com/trents-skull)

![3D model of the skull](skull.jpg)

## Print files

All files are in millimetres at life size (149 × 189 × 151 mm assembled).

| File | What it is |
| --- | --- |
| [skull_print_part1_cap.stl](print/skull_print_part1_cap.stl) | Top of the skull |
| [skull_print_part2_base.stl](print/skull_print_part2_base.stl) | Bottom of the skull, open so you can see inside |
| [skull_print_onepiece.stl](print/skull_print_onepiece.stl) | The whole skull in one piece |

The cap and base have four matching 2.1 mm holes for alignment pins. The scan stops below the nose, so there is no lower jaw. Small air pockets were filled and very thin bone was thickened to make it easier to print, so this is not a medical model.

## Scripts

The [scripts](scripts) folder has the Python code that turned the scan into the print files. The scan itself is not included. The code is tuned to this one scan, so it won't work on another without changes.

```
pip install -r requirements.txt
python scripts/geo.py path/to/scan     # read the scan slices
python scripts/fuse.py                 # combine two sets of slices into one sharper volume
python scripts/skull.py scripts        # separate the skull and build its surface
python scripts/vox.py scripts          # prepare it for cleanup
python scripts/air.py path/to/scan     # find the air spaces
python scripts/clean.py scripts        # clean up for printing and split in two
python scripts/export.py print         # save the STL files
```
