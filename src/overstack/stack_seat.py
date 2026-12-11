"""The two side rims guide a layer onto its flat bearing face."""
from geometry import box, cut, extrude, intersection, mirror_x, np, rectangle, trimesh, union

DEPTH = 1.4
RIM = 1.0
PLAY = .30
HEADROOM = .20
EDGE_BEVEL = .10
RETURN = 27.0  # Stop the front and rear returns before the rear locks.


def outline(inset=0):
    return rectangle(15, 15, 480, 272).buffer(15 - inset, quad_segs=32)


def taper(z0, inset0, z1, inset1):
    rings = []
    for z, inset in ((z0, inset0), (z1, inset1)):
        xy = np.asarray(outline(inset).exterior.coords)[:-1]
        rings.append(np.column_stack((xy, np.full(len(xy), z))))
    return trimesh.convex.convex_hull(np.vstack(rings))


def upper_rim(height):
    # Material is thickest where the rim meets the wall. Its inside face
    # flares outward by exactly the rise, including around the R15 corners.
    z = height
    stock = intersection(extrude(outline(), z - .1, DEPTH + .1),
                         box(-1, -1, z - 1, RETURN + 1, 289, DEPTH + 2))
    bore = taper(z - .2, RIM + DEPTH + .2, z + DEPTH + .2, RIM - .2)
    # Leave the HT rail joint a full-width base for its two catching shoulders.
    seam = box(-1, 155, z - 1, RETURN + 2, 25, DEPTH + 2)
    return cut(cut(stock, bore), seam)


def bottom_relief():
    # Keep the bottom of the layer flat. A short shoulder covers the crest
    # when seated, with one layer of vertical clearance under the shoulder.
    stop = DEPTH + HEADROOM
    blank = box(-1, -1, stop - .01, RETURN + PLAY + 1, 289, EDGE_BEVEL + .01)
    main = cut(box(-1, -1, -.1, RETURN + PLAY + 1, 289, stop + .1),
               taper(-.2, RIM + DEPTH + PLAY + .2, stop + .1, RIM + PLAY - HEADROOM - .1))
    edge = cut(blank, taper(stop - .1, EDGE_BEVEL + .1, stop + EDGE_BEVEL + .1, -.1))
    seam = box(-1, 155 + PLAY, -.2, RETURN + 2, 25 - 2 * PLAY, stop + 2)
    return cut(union([main, edge]), seam)


def shape_end(mesh, height, right):
    rim, relief = upper_rim(height), bottom_relief()
    if right:
        rim, relief = mirror_x(rim), mirror_x(relief)
    return cut(union([mesh, rim]), relief)


def shape_top(mesh, width):
    relief = bottom_relief()
    return cut(mesh, union([relief, mirror_x(relief, width)]))
