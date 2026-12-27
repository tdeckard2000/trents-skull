import sys,trimesh
o=sys.argv[1]
for a,b in {'skull_print':'skull_print_onepiece','skull_cap':'skull_print_part1_cap','skull_base':'skull_print_part2_base'}.items():
    trimesh.load(a+'.ply',process=False).export(f'{o}/{b}.stl')
    m=trimesh.load(f'{o}/{b}.stl'); print(b,'watertight',m.is_watertight,'bodies',m.body_count,'mm',m.extents.round(1),'triangles',len(m.faces))
