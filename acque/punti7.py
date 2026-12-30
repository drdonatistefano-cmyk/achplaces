"""Punti sbagliati di luoghi già in guida, trovati nel settimo giro (29/12/2026). Si lancia dopo monta.py."""
import json
f='/home/claude/pub/sorgenti/data/coord-luoghi.json';P=json.load(open(f))
for k,q in {'castelbello-ciardes-bz--castel-castelbello':[46.62803,10.89827],'roccastrada-gr--chiesa-di-san-martino-a-roccatederighi':[43.02518,11.0781],'roma-rm--borgo-di-ostia-antica-e-castello-di-giul':[41.75957,12.30148],'roma-rm--parco-archeologico-di-ostia-antica':[41.75831,12.29771],'barberino-tavarnelle-fi--chiesa-di-santa-maria-della-neve-a-san-d':[43.53577,11.23484]}.items():
    assert k in P,k;P[k]=q+['o']
json.dump(P,open(f,'w'),ensure_ascii=False,separators=(',',':'));print('5 punti corretti')
