# Figura 5.1 redesenhada para leitura no documento impresso (16 cm de largura, fontes de 9 a 11 pt)
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams.update({'font.family': 'STIXGeneral', 'mathtext.fontset': 'stix', 'font.size': 10,
                     'axes.edgecolor': '#555555', 'axes.linewidth': 0.6})
d = pd.read_csv('../resultados/09a_curva_especificacao.csv')
d['sig'] = d.p < 0.05
ACC, GREY, CI = '#1f5fbf', '#8c8c8c', '#d4d4d4'

fig, axes = plt.subplots(3, 1, figsize=(6.3, 7.6), sharey=True)
for ax, pil, nome in zip(axes, ['Social', 'Governança', 'Ambiental'],
                         ['Social (IDH Não-Renda, anos de estudo, esperança de vida)',
                          'Governança (GE, Rule of Law, Control of Corruption, índice WGI)',
                          'Ambiental (intensidade de carbono, CO$_2$ per capita, PM2.5, renováveis)']):
    x = d[d.pilar == pil].sort_values('efeito_1dp').reset_index(drop=True)
    i = np.arange(len(x))
    lo, hi = x.efeito_1dp - 1.96 * x.ep_1dp, x.efeito_1dp + 1.96 * x.ep_1dp
    ax.vlines(i, lo, hi, color=CI, lw=0.6, zorder=1)
    ax.scatter(i[~x.sig], x.efeito_1dp[~x.sig], s=5, color=GREY, zorder=2, lw=0)
    ax.scatter(i[x.sig], x.efeito_1dp[x.sig], s=6, color=ACC, zorder=3, lw=0)
    ax.axhline(0, color='#333333', lw=0.7, zorder=2)
    pos, neg = int(((x.sig) & (x.efeito_1dp > 0)).sum()), int(((x.sig) & (x.efeito_1dp < 0)).sum())
    ax.set_title(f'{nome}', loc='left', fontsize=10.5, pad=4)
    ax.text(0.99, 0.94, f'significativas a 5%: {pos} positivas, {neg} negativas (de {len(x)})',
            transform=ax.transAxes, ha='right', va='top', fontsize=9.5, color='#222222')
    ax.set_xlim(-5, len(x) + 4); ax.set_ylim(-5, 7)
    ax.set_yticks([-4, -2, 0, 2, 4, 6]); ax.tick_params(labelsize=9, length=2)
    ax.grid(axis='y', color='#ececec', lw=0.5, zorder=0)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    ax.set_xticks([0, 96, 192, 288, 383]); ax.set_xticklabels(['1', '96', '192', '288', '384'])
axes[1].set_ylabel('Efeito de +1 desvio-padrão no crescimento médio anual (p.p.)', fontsize=10)
axes[-1].set_xlabel('Especificações, ordenadas pelo efeito estimado', fontsize=10)
h1 = plt.Line2D([], [], marker='o', ls='', color=ACC, ms=4, label='significativa a 5%')
h2 = plt.Line2D([], [], marker='o', ls='', color=GREY, ms=4, label='não significativa')
h3 = plt.Line2D([], [], color=CI, lw=2, label='IC de 95%')
fig.legend(handles=[h1, h2, h3], loc='lower center', ncol=3, frameon=False, fontsize=9.5, bbox_to_anchor=(0.5, -0.005))
fig.tight_layout(rect=(0, 0.03, 1, 1), h_pad=1.2)
fig.savefig('../resultados/figura_5_1_python.png', dpi=300, facecolor='white')
print('ok', (d.efeito_1dp - 1.96 * d.ep_1dp).min(), (d.efeito_1dp + 1.96 * d.ep_1dp).max())
