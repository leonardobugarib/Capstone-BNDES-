import sys, pandas as pd, geopandas as gpd, matplotlib.pyplot as plt, numpy as np
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
"""T-31: mapas de crédito e subsídio por habitante por UF (2011-2023), a partir de outputs/tables/t12_custo_fiscal.csv.
Uso: python src/mapa_uf.py outputs/tables/t12_custo_fiscal.csv <brazil-states.geojson>
População = subsídio / subsídio por habitante (mesma população média da T-12)."""
t=pd.read_csv(sys.argv[1]); u=t[t.tabela=='ranking_uf'].copy()
u['pop']=u.subs_dpmfi_bi*1e9/u.pc_dpmfi
u['cred_pc']=u.valor_bi*1e9/u['pop']
reg={'N':['AC','AP','AM','PA','RO','RR','TO'],'NE':['AL','BA','CE','MA','PB','PE','PI','RN','SE'],'CO':['DF','GO','MT','MS'],'SE':['ES','MG','RJ','SP'],'S':['PR','RS','SC']}
nome={'N':'Norte','NE':'Nordeste','CO':'Centro-Oeste','SE':'Sudeste','S':'Sul'}
u['reg']=u.grupo.map({s:r for r,l in reg.items() for s in l})
g=gpd.read_file(sys.argv[2]).merge(u,left_on='sigla',right_on='grupo')
r=u.groupby('reg').agg(valor=('valor_bi','sum'),subs=('subs_dpmfi_bi','sum'),pop=('pop','sum'))
r['cred_pc']=r.valor*1e9/r['pop']; r['subs_pc']=r.subs*1e9/r['pop']; r['share']=r.valor/r.valor.sum()*100; r['share_pop']=r['pop']/r['pop'].sum()*100
r.index=r.index.map(nome); print(r.round(1).sort_values('cred_pc',ascending=False).to_string())
print(u[['grupo','reg','valor_bi','cred_pc','pc_dpmfi','pop']].sort_values('cred_pc',ascending=False).round(1).to_string())
u.to_csv('outputs/tables/t31_uf_por_habitante.csv',index=False); r.to_csv('outputs/tables/t31_regioes.csv')
blue=['#cce3fd','#84b9f3','#338ced','#1b64be','#0e3d7e']
orng=['#fde3cc','#f7b98a','#ef8a47','#c9621f','#8a3d0c']
ink='#14213D'; quiet='#5A6478'; bg='#FFFFFF'
fig,axs=plt.subplots(1,2,figsize=(16,8.2),dpi=150); fig.patch.set_facecolor(bg)
regs=g.dissolve('reg')
def draw(ax,col,bins,pal,title,fmt,neg=False):
    cm=ListedColormap(pal); nm=BoundaryNorm(bins,cm.N)
    ax.set_facecolor(bg)
    gg=g.copy()
    if neg:
        gneg=gg[gg[col]<=0]; gg=gg[gg[col]>0]
        gneg.plot(ax=ax,color='#e6e6e6',edgecolor='white',linewidth=0.8)
    gg.plot(ax=ax,column=col,cmap=cm,norm=nm,edgecolor='white',linewidth=0.8)
    regs.boundary.plot(ax=ax,color=ink,linewidth=1.4)
    for _,row in g.iterrows():
        p=row.geometry.representative_point(); v=row[col]
        dark = (not neg or v>0) and v>=bins[3]
        ax.annotate(row.sigla,(p.x,p.y),ha='center',va='center',fontsize=9,fontweight='bold',color='white' if dark else ink)
    ax.set_title(title,fontsize=15,color=ink,loc='left',fontweight='bold',pad=10)
    ax.axis('off')
    labs=[f'{fmt(bins[i])} a {fmt(bins[i+1])}' for i in range(len(pal))]
    labs[-1]=f'acima de {fmt(bins[-2])}'
    hs=[Patch(facecolor=c,edgecolor='none',label=l) for c,l in zip(pal,labs)]
    if neg: hs=[Patch(facecolor='#e6e6e6',label='zero ou negativo')]+hs
    ax.legend(handles=hs,loc='lower left',frameon=False,fontsize=10,labelcolor=quiet)
f=lambda x:f'R\$ {x:,.0f}'.replace(',','.')
draw(axs[0],'cred_pc',[0,1000,2500,5000,7500,1e9],blue,'Crédito por habitante (R\$ de 2024)',f)
draw(axs[1],'pc_dpmfi',[0,100,250,500,750,1e9],orng,'Subsídio por habitante (R\$ de 2024, cenário DPMFi)',f,neg=True)
fig.text(0.01,0.01,'2011 a 2023, crédito reembolsável a empresas, UF informada no contrato (contratos "IE" fora). Linhas escuras: regiões. Fonte: BNDES Dados Abertos, IBGE; cálculo do projeto (T-12).',fontsize=10,color=quiet)
plt.tight_layout(rect=[0,0.03,1,0.95]); fig.savefig('outputs/figures/t31_mapa_uf.png',facecolor=bg,dpi=150)
