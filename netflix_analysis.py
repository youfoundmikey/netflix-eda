import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
from wordcloud import WordCloud
import warnings
warnings.filterwarnings('ignore')
import os

OUT = '/home/claude/charts'
os.makedirs(OUT, exist_ok=True)

# ── Load & clean ──────────────────────────────────────────────────────────────
df = pd.read_csv('/mnt/user-data/uploads/netflix_titles.csv')
print(f"Shape: {df.shape}")
print(df.dtypes)
print(df.isnull().sum())

df['date_added'] = pd.to_datetime(df['date_added'].str.strip(), errors='coerce')
df['year_added'] = df['date_added'].dt.year
df['month_added'] = df['date_added'].dt.month

# Duration numeric
df['duration_num'] = df['duration'].str.extract(r'(\d+)').astype(float)

# Palette
RED   = '#E50914'
DARK  = '#221F1F'
GRAY  = '#564d4d'
LIGHT = '#f5f5f1'

plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'axes.facecolor': LIGHT,
    'figure.facecolor': 'white',
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.edgecolor': GRAY,
})

# ── Chart 1 : Movies vs TV Shows (donut) ─────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 5))
counts = df['type'].value_counts()
colors = [RED, DARK]
wedges, texts, autotexts = ax.pie(
    counts, labels=counts.index, autopct='%1.1f%%',
    colors=colors, startangle=90,
    wedgeprops=dict(width=0.55, edgecolor='white', linewidth=3),
    textprops={'fontsize': 13, 'color': DARK, 'fontweight': 'bold'},
)
for at in autotexts:
    at.set_color('white'); at.set_fontsize(12); at.set_fontweight('bold')
ax.set_title('Movies vs TV Shows on Netflix', fontsize=15, fontweight='bold', pad=18, color=DARK)
fig.tight_layout()
fig.savefig(f'{OUT}/chart1_donut.png', dpi=150, bbox_inches='tight')
plt.close()
print("Chart 1 done")

# ── Chart 2 : Content added per year (line) ───────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5))
yearly = df.groupby(['year_added','type']).size().unstack(fill_value=0)
yearly = yearly[yearly.index >= 2010]
for col, c in zip(yearly.columns, [RED, DARK]):
    ax.plot(yearly.index, yearly[col], marker='o', linewidth=2.5,
            color=c, label=col, markersize=6)
    for x, y in zip(yearly.index, yearly[col]):
        ax.annotate(str(y), (x, y), textcoords='offset points',
                    xytext=(0, 8), ha='center', fontsize=8, color=c)
ax.set_title('Content Added to Netflix per Year', fontsize=15, fontweight='bold', color=DARK)
ax.set_xlabel('Year', fontsize=11); ax.set_ylabel('Number of Titles', fontsize=11)
ax.legend(fontsize=11); ax.grid(axis='y', alpha=0.4)
ax.set_facecolor(LIGHT)
fig.tight_layout()
fig.savefig(f'{OUT}/chart2_yearly.png', dpi=150, bbox_inches='tight')
plt.close()
print("Chart 2 done")

# ── Chart 3 : Top 10 countries (horizontal bar) ───────────────────────────────
fig, ax = plt.subplots(figsize=(9, 6))
countries = df['country'].dropna().str.split(',').explode().str.strip()
top_countries = countries.value_counts().head(10)
bars = ax.barh(top_countries.index[::-1], top_countries.values[::-1],
               color=[RED if i == 0 else DARK for i in range(len(top_countries)-1, -1, -1)],
               edgecolor='white', linewidth=0.5)
for bar, val in zip(bars, top_countries.values[::-1]):
    ax.text(bar.get_width() + 30, bar.get_y() + bar.get_height()/2,
            str(val), va='center', fontsize=10, color=DARK, fontweight='bold')
ax.set_title('Top 10 Countries by Netflix Content Volume', fontsize=14, fontweight='bold', color=DARK)
ax.set_xlabel('Number of Titles', fontsize=11)
ax.set_facecolor(LIGHT); ax.grid(axis='x', alpha=0.4)
fig.tight_layout()
fig.savefig(f'{OUT}/chart3_countries.png', dpi=150, bbox_inches='tight')
plt.close()
print("Chart 3 done")

# ── Chart 4 : Top 10 genres (bar) ─────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 6))
genres = df['listed_in'].dropna().str.split(',').explode().str.strip()
top_genres = genres.value_counts().head(10)
palette = [RED if i == 0 else DARK for i in range(len(top_genres))]
ax.bar(top_genres.index, top_genres.values, color=palette, edgecolor='white')
for i, (g, v) in enumerate(zip(top_genres.index, top_genres.values)):
    ax.text(i, v + 30, str(v), ha='center', fontsize=9, fontweight='bold', color=DARK)
ax.set_title('Top 10 Genres on Netflix', fontsize=14, fontweight='bold', color=DARK)
ax.set_ylabel('Number of Titles', fontsize=11)
ax.set_xticklabels(top_genres.index, rotation=35, ha='right', fontsize=9)
ax.set_facecolor(LIGHT); ax.grid(axis='y', alpha=0.4)
fig.tight_layout()
fig.savefig(f'{OUT}/chart4_genres.png', dpi=150, bbox_inches='tight')
plt.close()
print("Chart 4 done")

# ── Chart 5 : Stacked bar – genres by type ────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 6))
genre_type = df[['type','listed_in']].copy()
genre_type = genre_type.assign(genre=genre_type['listed_in'].str.split(',')).explode('genre')
genre_type['genre'] = genre_type['genre'].str.strip()
top8 = genre_type['genre'].value_counts().head(8).index
gt_filtered = genre_type[genre_type['genre'].isin(top8)]
pivot = gt_filtered.groupby(['genre','type']).size().unstack(fill_value=0)
pivot = pivot.loc[top8]
pivot.plot(kind='bar', ax=ax, color=[RED, DARK], edgecolor='white', width=0.7)
ax.set_title('Top 8 Genres Breakdown by Content Type', fontsize=14, fontweight='bold', color=DARK)
ax.set_ylabel('Number of Titles', fontsize=11)
ax.set_xlabel('')
ax.set_xticklabels(pivot.index, rotation=35, ha='right', fontsize=9)
ax.legend(title='Type', fontsize=10)
ax.set_facecolor(LIGHT); ax.grid(axis='y', alpha=0.4)
fig.tight_layout()
fig.savefig(f'{OUT}/chart5_genre_type.png', dpi=150, bbox_inches='tight')
plt.close()
print("Chart 5 done")

# ── Chart 6 : Content ratings (count plot) ────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5))
rating_counts = df['rating'].value_counts().dropna()
# Remove non-rating entries
valid = ['G','PG','PG-13','R','NC-17','TV-Y','TV-Y7','TV-Y7-FV','TV-G','TV-PG','TV-14','TV-MA','UR','NR']
rating_counts = rating_counts[rating_counts.index.isin(valid)].sort_values(ascending=False)
colors_r = [RED if i == 0 else DARK for i in range(len(rating_counts))]
ax.bar(rating_counts.index, rating_counts.values, color=colors_r, edgecolor='white')
for i, v in enumerate(rating_counts.values):
    ax.text(i, v + 20, str(v), ha='center', fontsize=9, fontweight='bold', color=DARK)
ax.set_title('Distribution of Content Ratings on Netflix', fontsize=14, fontweight='bold', color=DARK)
ax.set_ylabel('Number of Titles', fontsize=11); ax.set_xlabel('Rating', fontsize=11)
ax.set_facecolor(LIGHT); ax.grid(axis='y', alpha=0.4)
fig.tight_layout()
fig.savefig(f'{OUT}/chart6_ratings.png', dpi=150, bbox_inches='tight')
plt.close()
print("Chart 6 done")

# ── Chart 7 : Movie duration histogram ────────────────────────────────────────
fig, ax = plt.subplots(figsize=(9, 5))
movies = df[df['type'] == 'Movie']['duration_num'].dropna()
ax.hist(movies, bins=40, color=RED, edgecolor='white', alpha=0.9)
ax.axvline(movies.mean(), color=DARK, linestyle='--', linewidth=2,
           label=f'Mean: {movies.mean():.0f} min')
ax.axvline(movies.median(), color=GRAY, linestyle=':', linewidth=2,
           label=f'Median: {movies.median():.0f} min')
ax.set_title('Distribution of Movie Durations on Netflix', fontsize=14, fontweight='bold', color=DARK)
ax.set_xlabel('Duration (minutes)', fontsize=11); ax.set_ylabel('Count', fontsize=11)
ax.legend(fontsize=10); ax.set_facecolor(LIGHT); ax.grid(axis='y', alpha=0.4)
fig.tight_layout()
fig.savefig(f'{OUT}/chart7_duration.png', dpi=150, bbox_inches='tight')
plt.close()
print("Chart 7 done")

# ── Chart 8 : Word cloud of titles ────────────────────────────────────────────
text = ' '.join(df['title'].dropna().tolist())
wc = WordCloud(width=900, height=450, background_color='white',
               colormap='Reds', max_words=120,
               collocations=False).generate(text)
fig, ax = plt.subplots(figsize=(11, 5.5))
ax.imshow(wc, interpolation='bilinear')
ax.axis('off')
ax.set_title('Word Cloud of Netflix Titles', fontsize=14, fontweight='bold', color=DARK, pad=12)
fig.tight_layout()
fig.savefig(f'{OUT}/chart8_wordcloud.png', dpi=150, bbox_inches='tight')
plt.close()
print("Chart 8 done")

# ── Key stats for the report ───────────────────────────────────────────────────
print("\n=== KEY STATS ===")
print(f"Total titles: {len(df)}")
print(f"Movies: {counts.get('Movie',0)}  |  TV Shows: {counts.get('TV Show',0)}")
print(f"Years range: {df['release_year'].min()} – {df['release_year'].max()}")
print(f"Top country: {top_countries.index[0]} ({top_countries.iloc[0]})")
print(f"Top genre: {top_genres.index[0]} ({top_genres.iloc[0]})")
print(f"Top rating: {rating_counts.index[0]} ({rating_counts.iloc[0]})")
print(f"Avg movie duration: {movies.mean():.1f} min")
print(f"Median movie duration: {movies.median():.1f} min")
print(f"Peak year added: {yearly.sum(axis=1).idxmax()} ({int(yearly.sum(axis=1).max())} titles)")
