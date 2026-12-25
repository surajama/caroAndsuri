"""Kulfi the cat, traced from Caroline's own photographs, to sit in the venue drawings.

His body and tail come from the photograph of him on the bookshelf, looking down over the edge. His ears are flat
against his head in that one, so his face comes from the photograph of him leaning on the vase.
"""
from math import cos, hypot, radians, sin

from pen import bow, curve


def furry(pts, step, tuft):
    """The same line, swelling gently into overlapping tufts of fur on its left-hand side."""
    steps = [hypot(b[0] - a[0], b[1] - a[1]) or 1e-9 for a, b in zip(pts, pts[1:])]
    count, out = max(2, round(sum(steps) / step)), [pts[0]]

    def at(want):
        """The point that far along the line, and the way the line is heading there."""
        i = 0
        while i < len(steps) - 1 and want > steps[i]:
            want, i = want - steps[i], i + 1
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        ux, uy = (bx - ax) / steps[i], (by - ay) / steps[i]
        return ax + ux * want, ay + uy * want, ux, uy
    ends = [0] + [(k + (.16 if k % 2 else -.16)) / count for k in range(1, count)] + [1]     # uneven, like real fur
    for k in range(1, count + 1):
        size = tuft * (1, 1.45, .8)[k % 3]
        for part in (.35, .7, 1):
            x, y, ux, uy = at(sum(steps) * (ends[k - 1] + (ends[k] - ends[k - 1]) * part))
            lift = size * part ** 2 if k < count else 0
            out.append((x + uy * lift + ux * lift * .5, y - ux * lift + uy * lift * .5))
        if k < count:
            out.append((x - ux * size * .5, y - uy * size * .5))
    return out


def kulfi(art, left, ledge, size):
    """Sitting on a ledge and peering over it, tail hanging down. left: his nose side; size: units per photograph pixel."""
    def b(*pts):                                    # the bookshelf photograph
        return [(left + (x - 608) * size, ledge + (y - 1389) * size) for x, y in pts]

    def f(*pts):                                    # the vase photograph: turned a little, and shrunk to fit his body
        c, s = cos(radians(-7)), sin(radians(-7))
        return b(*[(674 + .5 * ((x - 697) * c - (y - 1085) * s), 1240 + .5 * ((x - 697) * s + (y - 1085) * c)) for x, y in pts])

    def fur(pts, step=18, tuft=4.4):
        return furry(curve(pts, steps=6), step * size, tuft * size)

    # tail, then body, then front leg, then head: each hides what is behind it
    tail = fur(b((880, 1330), (926, 1349), (950, 1346), (975, 1339), (1002, 1334), (1032, 1335), (1060, 1341)), 22, 4) \
        + fur(b((1060, 1341), (1086, 1351), (1106, 1364), (1119, 1382), (1121, 1398), (1109, 1410), (1097, 1420), (1080, 1426), (1063, 1418), (1048, 1403), (1038, 1389)), 16, 8)[1:] \
        + fur(b((1038, 1389), (1018, 1382), (990, 1380), (955, 1381), (900, 1385)), 22, 3)[1:]
    art.solid('fur', tail)
    art.stroke('figure', *[bow(*b(*s)) for s in (
        ((1040, 1346), (1070, 1356), (1092, 1380)), ((1036, 1356), (1064, 1368), (1084, 1396)), ((1032, 1368), (1054, 1380), (1068, 1404)), ((1062, 1350), (1092, 1362), (1106, 1386)))])
    art.stroke('hair', *[bow(*b(*s)) for s in (((950, 1352), (962, 1360), (960, 1372)), ((978, 1346), (992, 1356), (990, 1370)), ((1006, 1342), (1020, 1352), (1018, 1368)))])

    body = fur(b((690, 1200), (722, 1191), (748, 1197), (776, 1199), (806, 1207), (832, 1221), (856, 1238), (876, 1259), (893, 1285), (905, 1312), (915, 1338), (922, 1360), (916, 1384)), 21, 4.4) \
        + fur(b((916, 1384), (900, 1386), (884, 1395), (864, 1398), (846, 1395), (838, 1406), (820, 1410), (800, 1402), (780, 1392), (752, 1389), (734, 1379), (722, 1356)), 17, 5)[1:] \
        + curve(b((722, 1356), (700, 1300), (680, 1240)), steps=4)[1:]
    art.solid('fur', body)
    art.stroke('figure',
               curve(b((797, 1364), (812, 1357), (836, 1354), (862, 1358), (882, 1368)), steps=5),                # hind foot tucked under
               curve(b((800, 1388), (790, 1372), (800, 1346), (822, 1318), (850, 1300)), steps=6),                 # thigh
               *[bow(*b(*s)) for s in (((838, 1406), (834, 1396), (838, 1386)), ((820, 1409), (817, 1399), (820, 1390)), ((864, 1397), (861, 1388), (865, 1380)))])
    art.stroke('hair', *[bow(*b(*s)) for s in (     # coat
        ((762, 1206), (768, 1220), (764, 1236)), ((788, 1208), (796, 1224), (793, 1242)), ((814, 1220), (822, 1236), (819, 1254)), ((840, 1236), (846, 1252), (842, 1270)),
        ((862, 1258), (868, 1274), (863, 1292)), ((880, 1286), (885, 1302), (880, 1320)), ((894, 1318), (898, 1334), (892, 1350)),
        ((752, 1262), (752, 1282), (744, 1300)), ((776, 1262), (778, 1284), (770, 1304)), ((800, 1268), (802, 1286), (794, 1304)), ((824, 1282), (826, 1296), (818, 1308)),
        ((744, 1318), (744, 1338), (738, 1354)), ((764, 1324), (764, 1346), (758, 1364)), ((784, 1318), (782, 1336), (776, 1350)), ((846, 1318), (850, 1332), (845, 1346)),
        ((868, 1322), (872, 1336), (867, 1350)), ((770, 1366), (772, 1376), (768, 1384)), ((748, 1364), (750, 1372), (746, 1380)))])

    leg = curve(b((648, 1290), (654, 1312), (668, 1326), (674, 1346), (673, 1362), (667, 1374), (667, 1386), (675, 1395), (688, 1398), (702, 1392), (713, 1379), (724, 1364), (731, 1344), (730, 1316), (728, 1280)), steps=6)
    art.solid('fur', leg)
    art.stroke('figure', *[bow(*b(*s)) for s in (((679, 1396), (677, 1388), (680, 1382)), ((690, 1397), (689, 1388), (693, 1382)))])
    art.stroke('hair', *[bow(*b(*s)) for s in (((688, 1350), (704, 1357), (722, 1352)), ((690, 1338), (706, 1344), (726, 1338)), ((686, 1363), (700, 1368), (714, 1364)))])

    head = f((588, 985), (600, 950), (618, 930), (634, 937), (648, 960), (659, 978)) \
        + curve(f((659, 978), (690, 974), (722, 984), (757, 998)), steps=4)[1:] + f((775, 987), (800, 976), (822, 979), (817, 1005), (803, 1034)) \
        + fur(f((803, 1034), (822, 1066), (834, 1104), (836, 1142), (822, 1178), (792, 1206), (760, 1222), (735, 1238), (700, 1246), (664, 1234), (630, 1214), (598, 1190), (572, 1158), (560, 1118), (560, 1076), (566, 1036), (588, 985)), 17, 5)[1:]
    art.solid('fur', head)
    art.stroke('figure', curve(f((602, 984), (610, 956), (621, 944), (632, 955), (645, 986)), steps=4), curve(f((772, 1006), (788, 992), (811, 988), (806, 1006), (795, 1026)), steps=4))
    for eye in (((631, 1079), (646, 1070), (664, 1075), (678, 1096), (660, 1103), (641, 1095)), ((727, 1106), (738, 1088), (755, 1084), (771, 1096), (758, 1110), (740, 1114))):
        art.stroke('figure', curve(f(*eye), close=True, steps=4))
        x, y = [sum(v) / 6 for v in zip(*f(*eye))]
        art.dot((x - 1.4 * size, y + .8 * size, round(5.4 * size, 2)))
    nose = f((684, 1138), (702, 1141), (720, 1138), (712, 1150), (701, 1158), (692, 1150))
    art.stroke('figure', nose + nose[:1], curve(f((664, 1168), (680, 1175), (700, 1168), (701, 1158), (700, 1168), (720, 1176), (740, 1167)), steps=4))
    art.stroke('hair', *[bow(*f(*s)) for s in (     # tabby forehead and cheeks, then whiskers
        ((702, 1004), (700, 1026), (706, 1052)), ((720, 1006), (721, 1028), (719, 1054)), ((678, 1008), (680, 1030), (690, 1054)), ((742, 1014), (740, 1032), (733, 1056)),
        ((590, 1086), (602, 1096), (620, 1098)), ((816, 1090), (804, 1102), (786, 1106)), ((588, 1112), (602, 1120), (618, 1120)), ((820, 1116), (806, 1126), (790, 1128)),
        ((688, 1112), (686, 1124), (684, 1134)), ((716, 1112), (718, 1124), (720, 1134)),
        ((656, 1146), (600, 1132), (538, 1140)), ((656, 1154), (606, 1152), (546, 1172)), ((748, 1146), (804, 1140), (862, 1156)), ((748, 1154), (800, 1160), (852, 1188)),
        ((676, 1204), (678, 1216), (672, 1228)), ((700, 1208), (702, 1222), (700, 1234)), ((726, 1204), (728, 1216), (724, 1226)))])
