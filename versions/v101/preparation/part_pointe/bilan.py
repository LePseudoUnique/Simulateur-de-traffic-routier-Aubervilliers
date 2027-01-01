import json,sys
for v in sys.argv[1:]:
    d=json.load(open(v+'/sources/donnees_page.json'));print('=====',v)
    for k,s in d['sit']['sit'].items():
        b=s['base']['pk'];print(k,{x:b[x][0] for x in('q','int','vcom','local','bus','att')},'sd q',b['q'][1])
        for c,z in s['ms']['central']['pk'].items():
            I=s['ind']['pk'][c];r=s['rues']['pk'][c];o=s['ms']['central']['off'][c];net=lambda a:'net' if a[2]>=.8 and abs(a[0])>=1 and abs(a[0])>=a[1] else 'pas net'
            print('  ',c,'q %.1f±%.1f %s'%(z['q_m'],z['q_sd'],net(I['q'])),'int %.1f±%.1f'%(z['int_m'],z['int_sd']),'bus %.1f±%.1f'%(z['bus_m'],z['bus_sd']),'v %.1f±%.1f %s'%(z['vcom_m'],z['vcom_sd'],net(I['vcom'])),'hp %s hm %s'%(I['hp'][0],I['hm'][0]),'jour %.1f±%.1f'%(o['q_m'],o['q_sd']),z['v_glob'],[tuple(x[:3]) for x in r['plus'][:4]])
