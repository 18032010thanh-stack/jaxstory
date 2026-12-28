"""One approved-story frame per locked scene. No timing or dialogue edits."""
import locks3 as locks

FRAMES = (
    39, 191, 218, 451, 555, 695, 896, 983, 1112, 1209,
    1371, 1440, 1591, 1735, 1843, 2013, 2167, 2226, 2459, 2612,
    2724, 2770, 2839, 2931, 3094, 3150, 3210, 3311, 3372, 3485,
    3578, 3653, 3739, 3781, 3983, 4030, 4106, 4236, 4318, 4387,
    4485, 4541, 4612, 4779, 4821, 4935, 5009, 5065, 5117, 5164,
    5252, 5347,
)
assert [locks.segment(f)[0] for f in FRAMES] == list(range(52))

def setting(f):
    i = locks.segment(f)[0]+1
    night = 678<=f<1281 or 2556<=f<2857 or 3051<=f<3112 or 3543<=f<4666 or f>=4833
    if i in (5,20,22,23):
        place = 'living'
    elif i in (6,7,8,9,10,21,35,47) or 4833<=f<4884 or 4947<=f<4977 or 5106<=f<5124:
        place = 'dining'
    elif i in (11,16,17,24,51,52) or 3196<=f<3242 or 73<=f<348 or 2350<=f<2480 or 2985<=f<3051:
        place = 'shop'
    elif (f<73 or i in (4,12,15,28,29) or (i==13 and locks.segment(f)[1]>.55)
          or 2179<=f<2304 or 2480<=f<2556 or 3242<=f<3276 or 3543<=f<3592
          or 5145<=f<5169 or 5199<=f<5235):
        place = 'town'
    elif 3592<=f<3639 or i==36:
        place = 'campus'
    else:
        place = 'study'
    return place, 'night' if night else 'day'
