import trimesh, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
c=trimesh.load('saida/Reprisa-Disquete-corpo.stl'); et=trimesh.load('saida/Reprisa-Disquete-etiqueta.stl')
fig,axs=plt.subplots(1,3,figsize=(15,5.6))
for ax,z,t in [(axs[0],0.3,'Corpo: base (z=0,3 mm)'),(axs[1],c.bounds[1][2]-0.25,'Corpo: topo (z=2,95 mm)')]:
    s=c.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
    for e in s.discrete: ax.fill(e[:,0],e[:,1],fc='#D85A30',ec='#4A1B0C',lw=.6,alpha=.8)
    ax.set_title(t); ax.set_aspect('equal'); ax.set_xlim(-3,93); ax.set_ylim(-3,97)
    ax.set_xlabel('mm'); ax.grid(alpha=.3)
s=et.section(plane_origin=[0,0,0.29],plane_normal=[0,0,1])
for e in s.discrete: axs[2].fill(e[:,0],e[:,1],fc='#FAEEDA',ec='#4A1B0C',lw=.6)
axs[2].set_title(f'Etiqueta: {et.extents[0]:.1f} x {et.extents[1]:.1f} x {et.extents[2]:.2f} mm'); axs[2].set_aspect('equal'); axs[2].grid(alpha=.3)
fig.suptitle('Porta-copos disquete Reprisa - 90 x 94 x 3,2 mm (base: modelo de NOT a lizard, dominio publico)')
plt.tight_layout(); plt.savefig('saida/previa-disquete.png',dpi=80)
