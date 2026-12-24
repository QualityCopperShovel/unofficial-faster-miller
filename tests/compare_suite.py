#!/usr/bin/env python3
"""Compare two Miller programs: compare_suite.py OFFICIAL PATCHED MILLER_SOURCE [REAL.csv:groupcol,groupcol,numcol,numcol ...]

Runs every command on every file with both programs and compares standard output, standard error and
exit code byte by byte. The files are generated odd and damaged CSV, Miller's own example data in nine
formats, and any real files named on the command line. Exits 1 if anything differs.
"""
import subprocess,sys,os,random,tempfile
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
OLD,NEW,SRC=(os.path.abspath(p) for p in sys.argv[1:4])
T=tempfile.mkdtemp(); W=T+os.sep; X=os.path.join(SRC,'docs','src','example.csv'); R=random.Random(44); odd={}
def w(n,b):
    odd[n]=W+n+'.csv'
    with open(odd[n],'wb') as f: f.write(b if isinstance(b,bytes) else b.encode())
nums=['1','2','10','-3','0','-0','0.0','-0.0','1.0','1.50','007','-007','1e5','1E-3','0x1F','0b11','0o17','inf','-Inf','NaN','nan','1_000','+5','.5','5.','-.5','9007199254740993','9007199254740992','9007199254740992.0','9223372036854775807','-9223372036854775808','9223372036854775808','123456789012345678901234567890','0.1','0.30000000000000004','','abc','-','.','1.2.3','true',' 7','7 ','1,5','a"b','é','日本','\\.','#x']
def q(s): return '"'+s.replace('"','""')+'"' if any(c in s for c in ',"\n\r') else s
def table(n,vals,cols=5,eol='\n'):
    out=['k,g,x,y,z']
    for i in range(n): out.append(','.join([str(i),R.choice(['a','b','c','']),q(R.choice(vals)),q(R.choice(vals)),q(R.choice(vals))]))
    return eol.join(out)+eol
w('mixednum',table(3000,nums)); w('smallmixed',table(40,nums)); w('crlf',table(1500,nums,eol='\r\n'))
w('plainnum',table(6000,[str(R.randint(-50,50)) for _ in range(60)]+['%.2f'%R.uniform(-9,9) for _ in range(60)]))
w('bigints',table(3000,[str(2**53+d) for d in range(-4,5)]+[str(2**62+d) for d in range(4)]+['-'+str(2**63)]))
w('bigmixed',table(3000,[str(2**53+d) for d in range(-4,5)]+['9007199254740992.0','NaN','1','1.0']))
w('voids',table(3000,['','','1','2.5','-4']))
w('empty',b''); w('onlynl',b'\n'); w('headeronly','k,g,x,y,z\n'); w('nofinalnl','k,g,x,y,z\n1,a,2,3,4'); w('trailcr',b'k,g,x,y,z\n1,a,2,3,4\r')
w('bom',b'\xef\xbb\xbfk,g,x,y,z\n1,a,2,3,4\n'); w('dupheader','k,g,x,x,x\n1,a,2,3,4\n5,b,6,7,8\n'); w('emptyheader','k,g,x,,\n1,a,2,3,4\n')
w('raggedshort','k,g,x,y,z\n1,a,2\n2,b,3,4,5\n'); w('raggedlong','k,g,x,y,z\n1,a,2,3,4,5,6\n2,b,3,4,5\n'); w('blanklines','k,g,x,y,z\n1,a,2,3,4\n\n2,b,3,4,5\n\n\n')
w('openquote','k,g,x,y,z\n1,a,"2,3,4\n2,b,3,4,5\n'); w('barequote','k,g,x,y,z\n1,a,2"2,3,4\n2,b,3,4,5\n'); w('badquote','k,g,x,y,z\n1,a,"2"2,3,4\n')
w('multiline','k,g,x,y,z\n'+''.join('%d,a,"line1\nline2, ""q""",%d,"%d"\n'%(i,i%7,i) for i in range(1500)))
w('quotedheader','"k","g","x","y","z"\n"1","a","2","3","4"\n'); w('comments','#hello, "there\nk,g,x,y,z\n#mid,1\n1,a,2,3,4\n'); w('spaces','k, g ,x,y,z\n1, a ,  2 ,3,4\n')
w('nul',b'k,g,x,y,z\n1,a\x00b,2,3,4\n2,\x00,3,4,5\n'); w('badutf8',b'k,g,x,y,z\n1,\xff\xfe,2,3,4\n2,\xc3,3,4,\xe2\x82\n'); w('lonecr',b'k,g,x,y,z\n1,a\rb,2,3,4\n\r\n2,b,\r,4,5\n')
w('longline','k,g,x,y,z\n'+''.join('%d,%s,%d,%d,%s\n'%(i,'ab'[i%2],i%9,i%5,'w'*n) for i,n in enumerate([10,4090,4096,65530,65536,65537,131072,200000,3,1])))
w('wide',','.join('c%d'%i for i in range(6000))+'\n'+'\n'.join(','.join(str(R.randint(0,99)) for _ in range(6000)) for _ in range(5))+'\n')
for m in range(4085,4101): w('edge%d'%m,'k,g,x,y,z\n1,a,2,3,'+'v'*(m-20)+'\n2,b,3,4,5\n') if m%4==0 else None
g=table(1200,nums).encode()
for s in range(12):
    b=bytearray(g); r=random.Random(s)
    for _ in range(r.choice([1,5,40])): b[r.randrange(len(b))]=r.choice(b'",\n\r\x00\xff#5')
    w('damaged%02d'%s,bytes(b[:r.randrange(len(b)//2,len(b))]))
w('random',bytes(random.Random(9).randrange(256) for _ in range(20000)))

def ops(a,b,x,y):
  S='count,sum,mean,min,max,mode,antimode,first,last,distinct_count,null_count,var,stddev,meaneb,skewness,kurtosis,median,p10,p25.2,p50,p98,iqr,lof,uof,minlen,maxlen'
  L=[f'--csv cat',f'--icsv --ojson cat',f'--icsv --oxtab head -n 200',f'--icsv --otsv cat',f'--icsv --ojsonl cat',f'--icsv --opprint head -n 100',f'--c2m head -n 50',f'--csv --quote-all cat',f'--csv --quote-original cat',f'--csv --ors crlf cat',
  f'--csv --ofs ; cat',f'--csv --ifs ; cat',f'--csv --allow-ragged-csv-input cat',f'--csv --implicit-csv-header cat',f'--csv --headerless-csv-output cat',f'--csv --lazy-quotes cat',f'--csv --pass-comments cat',f'--csv --skip-comments cat',f'--csv --records-per-batch 1 cat',f'--csv --records-per-batch 7 sort -nr {x}',f'--csvlite cat',f'--csv --no-dedupe-field-names cat',
  f'--csv --ofmt %.3f put $w=${{{x}}}*1.5',f'--csv -S put $w=${{{x}}}.1',f'--csv -A put $w=${{{x}}}+1',f'--csv -O put $w=${{{x}}}+1',f'--icsv --ojson put $t=typeof(${{{x}}});$u=${{{y}}}+${{{x}}}',f'--icsv --ojson put -q @s[${{{a}}}]=${{{x}}};end{{emit@s,"a"}}',
  f'--csv filter ${{{x}}}>3',f'--csv unset {b}']
  for fl in ('-f','-r','-nf','-nr','-c','-cr','-t','-tr'): L+= [f'--csv sort {fl} {x}',f'--csv sort {fl} {a} -nr {y}']
  L+=[f'--csv sort -nf {x} -f {y} -nr {a}',f'--icsv --ojson sort -f {a} then head -n 2 -g {a}',f'--csv sort -nr {x} then tac',f'--csv sort -nr {x} then head -n 4 then put $n=NR',
  f'--icsv --ojson stats1 -a {S} -f {x},{y}',f'--icsv --ojson stats1 -a {S} -f {x},{y} -g {a}',f'--icsv --ojson stats1 -i -a p1,p25,p50,p99 -f {x},{y} -g {b}',f'--csv stats1 -s -a sum,mean,min,max,p50 -f {x} -g {a}',f'--csv stats1 -a sum,mean,p50 --fr . --gr ^{a}$',f'--csv stats1 -w 3 -a sum,min,p50 -f {x} -g {a}',
  f'--icsv --ojson merge-fields -k -a {S} -f {x},{y} -o m',f'--icsv --opprint summary',f'--csv count-distinct -f {a},{b}',f'--csv uniq -g {a},{b} -c',f'--csv top -n 3 -f {x} -g {a} -a',f'--csv top -n 3 -f {x},{y} -g {a} --min',f'--csv step -a shift,delta,ewma -d 0.1 -f {x}',f'--csv nest --ivar ; -f {a}',f'--csv fill-down -a -f {x}',f'--csv fraction -f {x}',f'--icsv --ojson count-similar -g {a}',f'--csv reorder -e -f {a}',f'--csv nothing',f'--csv sec2gmt {x}']
  return L

jobs=[]
def job(args,data=b'',env={}): jobs.append((args,data,env))
def run(prog,args,data,env):
    p=subprocess.run([prog]+args,input=data,capture_output=True,timeout=300,env=dict(os.environ,**env))
    return p.stdout,p.stderr,p.returncode
for path in odd.values():
    for o in ops('g','k','x','y'): job(o.split(' ')+[path])
for spec in sys.argv[4:]:
    path,cols=spec.rsplit(':',1)
    for o in ops(*cols.split(',')): job(o.split(' ')+[path])
fmt={f:run(OLD,['--icsv','--o'+f,'cat',X],b'',{})[0] for f in ('csv','tsv','json','jsonl','xtab','pprint','md','dkvp','nidx')}
for i in fmt:
    for o in ('ocsv','otsv','ojson','oxtab','opprint','odkvp','onidx'):
        for v in ('cat','sort -nr quantity','head -n 1 -g shape'):
            job(['--i'+i,'--'+o]+(['--ifs',','] if i in ('dkvp','nidx') else [])+v.split(' '),fmt[i])
for a in (['--csv','cat'],['--csv','sort','-f','shape','-nr','index'],['--icsv','--ojson','stats1','-a','mean,p50','-f','quantity','-g','shape']):
    job(a,open(X,'rb').read()); job(a+[X,X]); job(a+[X,odd['plainnum']]); job(a+[W+'nosuchfile']); job(['--ofmt','%.4lf']+a+[X]); job(a+[X],env={'GOMAXPROCS':'1'})
P=['$z=$quantity.$index','$z=strlen($shape)','$z=splitax($shape,"a")[1]','$*=mapexcept($*,"k")','unset $shape','filter $index>3','$z=sort([5,2,3,1],"nr")[1]','$z=format_values is absent','$y=$nosuch','$z=1/0','$z=-$index**70','$z=$index.+3','$z=0x10+$index','$z=fmtnum($quantity,"%08.3lf")','$z=sec2gmt($index)','emit mapsum({"a":NR},{"b":2})','print $shape','dump','$z=percentiles([1,2,3,4],[25,75])','$z=median([3,1.0,1,2])','$z=strptime("2023-01-01","%Y-%m-%d")','func f(x) {return x*2} $z=f($index)','syntax error here','$z=asserting_null($shape)','$z=min($index,$quantity);$w=max($index,"a")','$z=$index<$quantity','$z=$quantity=="43.6498"','$quantity=$quantity','$z=$index//2 .+ 1','end{emit @x}','@c[$shape][$color]=$index;end{emit @c,"shape","color"}']

for p in P: job(['--icsv','--ojson','put',p,X]); job(['--csv','put','-q',p+';emit $*',X]); job(['--icsv','--opprint','put','-S',p,X])
for a in (['help','topics'],
    ['sort','--help'],
    ['stats1','--help'],
    ['help','list-functions'],
    ['help','type-arithmetic-info'],
    ['--usage'],
    ['nosuchverb'],
    ['--csv'],
    ['--nosuch'],
    ['-n','put','end{print 1}'],
    ['--icsv','--ojson','sort'],
    ['--c2p','split-lines',X],
    ['--csv','split','-n','2','--prefix',W+'split',X],
    ['--csv','tee',W+'tee.out',X],
    ['--csv','case','-u','-k','-f','shape',X],
    ['--csv','join','-j','shape','-f',X,X],
    ['--csv','join','--np','--ul','-s','-j','index','-f',X,X],
    ['--csv','nest','--evar',';','-f','shape',X],
    ['--icsv','--ojson','sort-within-records','-r',X],
    ['--csv','bar','-f','quantity','--lo','0','--hi','100',X],
    ['--csv','histogram','-f','quantity,index','--lo','0','--hi','100','--nbins','4',X],
    ['--icsv','--opprint','summary',X],
    ['--csv','utf8-to-latin1',X],
    ['--c2j','reshape','-i','index,quantity','-o','k,v',X]): job(a)

def one(j):
    r=run(OLD,*j); s=run(NEW,*j)
    return r==s,r[2]==0 and len(r[0])>0,j
n=Counter()
with ThreadPoolExecutor(max(1,min(4,os.cpu_count() or 1))) as ex:
    for same,good,j in ex.map(one,jobs):
        n['compared']+=1; n['different']+=not same; n['succeeding with output']+=good
        if not same: print('DIFFERENT: mlr',' '.join(j[0]))
print('%d commands compared, %d different (%d of them succeed and print something)'%(n['compared'],n['different'],n['succeeding with output']))
sys.exit(1 if n['different'] else 0)
