const a=require('assert'),fs=require('fs'),{comImpact:f}=new Function(fs.readFileSync(__dirname+'/commerces.js','utf8')+';return{comImpact,CH}')();
const near=(x,y)=>a(Math.abs(x-y)<1e-9,x+' != '+y),T=(...l)=>l.map(([B,A])=>({b:i=>B[i],a:i=>A[i]}));
const d={familles:['alimentaire','automobile'],commerces:Array.from({length:10},(_,i)=>[0,0,0,1,i])},B=Array(10).fill(100),M=v=>[v,...B.slice(1)];
let r=f(d,T([B,B]),0);a.deepEqual([r.calme,r.charge,r.flou],[0,0,0]);r.net.forEach(v=>near(v,0));
r=f(d,T([B,M(0)]),0);near(r.net[2],.8);near(r.segs[0].v[2],8);      // une rue sur dix à +8 % : +0,8 % en ville
near(f(d,T([B,M(0)]),1).net[0],0);near(f(d,T([B,M(0)]),.5).net[0],-.5);
near(f(d,T([B,M(50)]),0).segs[0].v[2],4);a.equal(f(d,T([B,M(90)]),0).segs[0].st,'stable');
r=f(d,T([B,M(200)]),0);a.equal(r.charge,1);near(r.net[0],0);
r=f(d,T([B,M(0)],[B,M(200)]),0);a.equal(r.flou,1);near(r.net[2],.4);a(r.sd[2]>0);  // tirages en désaccord
r=f(d,T([B,M(0)],[B,M(0)],[B,M(0)],[B,M(0)],[B,B]),0);a.equal(r.segs[0].st,'calme');near(r.segs[0].v[2],6.4);
r=f({familles:d.familles,commerces:[[0,0,1,1,0],[0,0,0,3,-1]]},T([[100],[0]]),0);near(r.segs[0].v[2],0);near(r.net[0],-2.5);
console.log('tests du calcul : OK');
