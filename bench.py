"""Compare cold CLI runs, sampling proportional memory of the full tree."""
import psutil, subprocess, time, statistics
for args in ([], ['--js']):
    runs = []
    for _ in range(3):
        start = time.monotonic()
        p = subprocess.Popen(['./feather','https://example.org',*args,'title'],stdout=subprocess.PIPE)
        root = psutil.Process(p.pid)
        peak = 0
        while p.poll() is None:
            try:
                peak = max(peak,sum(c.memory_full_info().pss for c in [root,*root.children(recursive=True)]))
            except psutil.NoSuchProcess:
                pass
            time.sleep(.005)
        assert p.returncode==0 and p.stdout.read().strip()==b'Example Domain'
        runs.append((round(time.monotonic()-start,3),round(peak/1048576,2)))
    print(args, runs, 'median s, MiB',list(map(statistics.median,zip(*runs))),flush=True)
