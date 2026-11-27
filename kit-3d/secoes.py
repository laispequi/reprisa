import trimesh, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, sys
m=trimesh.load(sys.argv[1]); out=sys.argv[2]
b=m.bounds; print('bounds',b)
fig,axs=plt.subplots(2,3,figsize=(18,11))
specs=[(2,0.15),(2,0.5),(2,0.9),(0,0.25),(0,0.5),(1,0.5)]
for ax,(axis,f) in zip(axs.flat,specs):
    o=np.zeros(3); n=np.zeros(3); n[axis]=1; o[axis]=b[0][axis]+f*(b[1][axis]-b[0][axis])
    s=m.section(plane_origin=o,plane_normal=n)
    if s is None: ax.set_title('vazio'); continue
    for e in s.discrete:
        keep=[i for i in range(3) if i!=axis]; ax.plot(e[:,keep[0]],e[:,keep[1]],'k-',lw=0.7)
    ax.set_aspect('equal'); ax.grid(True,alpha=.3); ax.set_title(f"corte {'XYZ'[axis]}={o[axis]:.1f} (eixos {'XYZ'[[i for i in range(3) if i!=axis][0]]},{'XYZ'[[i for i in range(3) if i!=axis][1]]})")
plt.tight_layout(); plt.savefig(out,dpi=70)
