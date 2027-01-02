"""The timetable days kept in memory. Offline, a tiny made-up timetable. Run: python3 test_app.py"""
import io
import time
import zipfile

import app

fails = 0


def check(name, got, want):
    global fails
    if got != want:
        fails += 1
        print(f"FAIL {name}: got {got!r}, want {want!r}")


buf = io.BytesIO()
with zipfile.ZipFile(buf, "w") as z:
    z.writestr("calendar.txt", "h\nALL,1,1,1,1,1,1,1,20270101,20271231\n")
    z.writestr("calendar_dates.txt", "h\n")
    z.writestr("trips.txt", "h\n6,T1,ALL\n")
    z.writestr("stop_times.txt", "h\nT1,631S,10:00:00,10:00:00,1\nT1,635S,10:10:00,10:10:00,2\n")
built = []
app.log = lambda *a: built.append(a[0].split()[2].rstrip(":")) if a[0].startswith("timetable for") else None
app._sched.update(zip=zipfile.ZipFile(buf), at=time.time(), days={})

for d in ("20270102", "20270103"):   # made ahead
    app._sched_day(d)
for d in ("20270107", "20270108"):   # a trip on Friday: that day and the one before
    app._sched_day(d)
built.clear()
for _ in range(3):   # then trips today: today and yesterday, several times
    for d in ("20270101", "20270102"):
        trips = app._sched_day(d)
check("made once each at most, then kept", (built.count("20270101"), built.count("20270102")), (1, 1))
check("the right trains", [(t["id"], t["route"], len(t["stops"])) for t in trips], [("T1", "6", 2)])
check("... for the right day", time.strftime("%Y%m%d %H:%M", time.localtime(trips[0]["stops"][0][1])), "20270102 10:00")
check("no more days than allowed", len(app._sched["days"]) <= app.SCHED_DAYS, True)
print("trains app: " + ("all passed" if not fails else f"{fails} failed"))
raise SystemExit(1 if fails else 0)
