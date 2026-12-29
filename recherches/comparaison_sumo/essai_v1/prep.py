import sys
S=sys.argv[1];s=open(f'{S}/v72/sources/moteur_v71.js').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a,s.count(a)); s=s.replace(a,b)
r("var curUsageEdges = new Float64Array(M);","var curUsageEdges = new Float64Array(M); var uA=new Float64Array(M),uB=new Float64Array(M),cA=new Float64Array(M),cB=new Float64Array(M),gaps=[];")
r("curUsageEdges[ei] = 0.0;","curUsageEdges[ei] = 0.0; cA[ei]=0; cB[ei]=0;")
r("curUsageEdges[pe] += wTrip;","curUsageEdges[pe] += wTrip; if(activeWeight===curTt) cA[pe]+=wTrip; else cB[pe]+=wTrip;")
r("        for (var ej = 0; ej < M; ej++) {\n          usageEdges[ej] =","""        var _n=0,_d=0; for (var eg=0;eg<M;eg++){ if(!openEval[eg]) continue; _n+=uA[eg]*curTt[eg]+uB[eg]*routeCost[eg]; _d+=cA[eg]*curTt[eg]+cB[eg]*routeCost[eg]; }
        if(it>0) gaps.push(_n/_d-1); for (eg=0;eg<M;eg++){ uA[eg]=keepW*uA[eg]+msaW*cA[eg]; uB[eg]=keepW*uB[eg]+msaW*cB[eg]; }
        for (var ej = 0; ej < M; ej++) {
          usageEdges[ej] =""")
r("return {\n        times: times,","return { gaps: gaps, usageE: Float64Array.from(usageEdges),\n        times: times,")
open('m.js','w').write(s)
