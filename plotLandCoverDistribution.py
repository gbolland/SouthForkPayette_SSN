import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

files = {
    'entire watershed':  'Land Cover/landCoverClassifications.csv',
    'med + high sev burn': 'Land Cover/medSevLandCover.csv',
    'high sev burn':       'Land Cover/highSevLandCover.csv',
}

custom_colors = {
    'Evergreen Forest': 'darkgreen',
    'Shrub/Scrub': 'orange',
    'Open Water': 'blue',
    'Grassland/Herbaceous':'yellow'
}

dfs = {}
for label, path in files.items():
    d = pd.read_csv(path, index_col=0)
    d = d.drop(columns=['area_km'], errors='ignore')
    dfs[label] = d

# align sites and classes across all three tables turning missing into 0 
sites = list(dfs['entire watershed'].index)
classes = sorted(set().union(*[d.columns for d in dfs.values()]))
for label in dfs:
    dfs[label] = dfs[label].reindex(index=sites, columns=classes).fillna(0)

# consistent color per class across every pie
cmap = matplotlib.colormaps['tab20']
color_map = {c: cmap(i % 20) for i, c in enumerate(classes)}

# only legend entries for classes that appear somewhere
used = [c for c in classes if any(dfs[l][c].sum() > 0 for l in dfs)]
color_map.update(custom_colors)
handles = [plt.Rectangle((0, 0), 1, 1, color=color_map[c]) for c in used]

#plot
def draw_page(site_chunk):
    n = len(site_chunk)
    fig, axes = plt.subplots(n, 3, figsize=(10, 3.0 * n), squeeze=False)

    for r, site in enumerate(site_chunk):
        for c, label in enumerate(dfs):
            ax = axes[r, c]
            vals = dfs[label].loc[site]
            nonzero = vals[vals > 0]

            if nonzero.empty:                       # e.g. no burn overlap
                ax.text(0.5, 0.5, 'None', ha='center', va='center',
                        transform=ax.transAxes, fontsize=10, color='gray')
                ax.axis('off')
            else:
                ax.pie(nonzero, colors=[color_map[k] for k in nonzero.index],
                       wedgeprops=dict(edgecolor='white', linewidth=0.5))
                ax.set_aspect('equal')

            if r == 0:
                ax.set_title(label, fontsize=12)
            if c == 0:
                ax.text(-0.1, 0.5, site, transform=ax.transAxes, rotation=90,
                        ha='right', va='center', fontsize=12)

    fig.legend(handles, used, loc='center left', bbox_to_anchor=(0.86, 0.5),
               title='Land cover', fontsize=9)
    fig.tight_layout(rect=[0.03, 0, 0.85, 1])
    return fig


pages = [sites[i:i + 6] for i in range(0, len(sites), 6)]
with PdfPages('Land Cover/landcover_pies.pdf') as pdf:
    for k, chunk in enumerate(pages, start=1):
        fig = draw_page(chunk)
        pdf.savefig(fig, bbox_inches='tight')

plt.show()