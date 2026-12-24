#!/usr/bin/env python3
"""bench.py OFFICIAL PATCHED : time both on a made-up 40 MB CSV file; the best of 7 runs, taking turns."""
import subprocess,sys,os,random,tempfile,time
R=random.Random(1); path=os.path.join(tempfile.mkdtemp(),'b.csv'); names=['n%04d'%i for i in range(5000)]
with open(path,'w',newline='') as f:
    f.write('id,name,region,amount,score,when\n')
    for i in range(800000): f.write('%d,%s,%s,%d,%.3f,2026-%02d-%02d\n'%(i,R.choice(names),R.choice(('north','south','east','west')),R.randint(1,99999),R.gauss(50,20),R.randint(1,12),R.randint(1,28)))
C=[('start and stop','--version'),('copy CSV','--csv cat FILE'),('CSV to JSON','--icsv --ojson cat FILE'),('sort by number','--csv sort -nr amount FILE'),('sort by text, then number','--csv sort -f name -nr score FILE'),
 ('statistics per group','--icsv --ojson stats1 -a count,mean,min,p50,max -f amount,score -g name FILE'),('sum per group','--icsv --opprint stats1 -a sum -f amount -g region FILE'),('count distinct','--csv count-distinct -f name,region FILE'),('compute a column (DSL)','--csv put $z=$amount*$score FILE'),('filter (DSL)','--csv filter $amount>50000 FILE'),('JSON lines in and out','--icsv --ojsonl head -n 200000 FILE')]
print('%d MB, %d processors\n\n| Command | Official | Patched | Times faster |\n|---|---|---|---|'%(os.path.getsize(path)>>20,len(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else os.cpu_count()))
for name,c in C:
    best=[9e9,9e9]; a=[path if x=='FILE' else x for x in c.split(' ')]
    for i in range(7):
        for k in (0,1):
            t=time.perf_counter(); subprocess.run([os.path.abspath(sys.argv[1+k])]+a,stdout=subprocess.DEVNULL,check=True); best[k]=min(best[k],time.perf_counter()-t)
    print('| %s | %.0f ms | %.0f ms | %.1f |'%(name,best[0]*1000,best[1]*1000,best[0]/best[1]),flush=True)
