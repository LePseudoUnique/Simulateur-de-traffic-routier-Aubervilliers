import openpyxl,csv,glob
for z in('log','pop','act'):
    f=glob.glob(z+'/*.xlsx')[0]
    wb=openpyxl.load_workbook(f,read_only=True);s=[x for x in wb.sheetnames if x.upper().startswith('IRIS')][0]
    h=None;out=[]
    for r in wb[s].iter_rows(values_only=True):
        if h is None:h=r
        elif str(r[0]).startswith('93001'):out.append(r)
    csv.writer(open(z+'_93001.csv','w')).writerows([h]+out);print(z,len(out),len(h))
    for c in h:
        if any(k in str(c).lower() for k in('voit','station','ménage','transp','actifs occ','marche','deux-roues','population')):print('   ',c)
    if z=='log':
        for r in wb['Précision'].iter_rows(values_only=True):
            if r and r[0] and ('voiture' in str(r[0]).lower() or 'station' in str(r[0]).lower() or r[0]=='VAR_LIB'):print(r)
