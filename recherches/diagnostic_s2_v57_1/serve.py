import glob,os,sys,time,types,traceback
f=glob.glob('etude*.py')[0];src=open(f,encoding='utf-8').read()
a="        q = np.maximum(q_sim, bg)   # v57"
if a in src: src=src.replace(a,"        q = (q_sim + bg) if globals().get('BG_SUM') else np.maximum(q_sim, bg)   # v57")
i=src.index("def main(argv=None):");k="    rows = []\n    peak_results = []\n";assert src.count(k)==1
src=src.replace(k,"    globals()['CAP'] = dict(locals())\n    raise SystemExit(0)\n"+k)
m=types.ModuleType('sim');m.__file__=os.path.abspath(f);sys.modules['sim']=m
exec(compile(src,m.__file__,'exec'),m.__dict__)
try:m.main(['--rapide','--sans-accidents'])
except SystemExit:pass
print('READY',flush=True);C=m.CAP;done=set();end=time.time()+7000
tag=sys.argv[1]
while time.time()<end:
    for j in sorted(glob.glob(f'../jobs/{tag}_*.py')):
        if j in done: continue
        done.add(j)
        if os.fork()==0:
            sys.stdout=sys.stderr=open(j[:-3]+'.out','w',buffering=1)
            try:exec(open(j).read(),{'m':m,'C':C})
            except BaseException:traceback.print_exc()
            print('END');os._exit(0)
    time.sleep(1)
