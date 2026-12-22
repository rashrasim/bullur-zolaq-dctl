"""Colour of a double reflection for one MgF2 layer made for a given wavelength; two glass surfaces of index 1.7."""
import numpy as np
from optics import fresnel
one = np.ones(1)
for c in (None, .45, .50, .55, .60, .65, .70):
    r = np.array([float(np.ravel(fresnel(one, one * 1.7, one, one, l, c))[0]) ** 2 for l in (.61, .546, .465)])
    print("bare   " if c is None else f"{c * 1000:.0f} nm ", "r g b", np.round(r / r.max(), 3), " strength against bare glass 1/%.0f" % ((.7 / 2.7) ** 4 / r.max()))