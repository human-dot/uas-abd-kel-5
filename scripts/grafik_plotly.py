"""
Grafik Bab 6 (PB1-PB4) dengan Plotly.
Angka diambil dari output Spark 02_analisis.py (Amazon Fashion, 2.473.301 ulasan).

Instal:   pip install plotly pandas kaleido
Jalankan: python grafik_plotly.py
Hasil:    folder grafik/ berisi file .html (interaktif) dan .png (untuk laporan)
"""
import os
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

OUT = "grafik"
os.makedirs(OUT, exist_ok=True)

BIRU, ABU, ORANYE = "#2b6cb0", "#718096", "#dd6b20"
FONT = dict(family="Arial, sans-serif", size=14)


def tata(fig, judul, lebar=900, tinggi=500):
    """Tata letak umum: judul, font, format angka Indonesia (1.000 dan 0,5)."""
    fig.update_layout(
        title=dict(text=judul, x=0.5),
        template="simple_white",
        font=FONT,
        width=lebar,
        height=tinggi,
        separators=",.",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


def simpan(fig, nama):
    fig.write_html(f"{OUT}/{nama}.html", include_plotlyjs="cdn")
    try:
        fig.write_image(f"{OUT}/{nama}.png", scale=2)  # butuh kaleido
        print("OK  ", nama, "(.html + .png)")
    except Exception as e:
        print("OK  ", nama, "(.html saja; PNG gagal:", type(e).__name__, ")")


# ---------------------------------------------------------------- PB1 tahunan
tahun = pd.DataFrame({
    "tahun": list(range(2002, 2024)),
    "jumlah": [6, 10, 34, 69, 152, 855, 1162, 1400, 1852, 2965, 7326, 22703,
               59000, 126702, 285540, 367791, 365684, 408044, 309192, 305974,
               171452, 35388],
    "rating": [4.833, 4.5, 3.941, 3.754, 4.026, 4.187, 4.269, 4.259, 4.165,
               4.107, 4.173, 4.127, 4.095, 4.101, 4.06, 3.988, 3.971, 4.0,
               3.98, 3.822, 3.778, 3.921],
})

fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.65, 0.35],
                    vertical_spacing=0.06)
fig.add_trace(go.Bar(x=tahun.tahun, y=tahun.jumlah, marker_color=BIRU,
                     name="Jumlah ulasan",
                     hovertemplate="%{x}: %{y:,} ulasan<extra></extra>"), row=1, col=1)
fig.add_trace(go.Scatter(x=tahun.tahun, y=tahun.rating, mode="lines+markers",
                         line=dict(color=ORANYE), marker=dict(size=8),
                         name="Rating rata-rata",
                         hovertemplate="%{x}: %{y:.2f}<extra></extra>"), row=2, col=1)
fig.update_yaxes(title_text="Jumlah ulasan", tickformat=",d", row=1, col=1)
fig.update_yaxes(title_text="Rating rata-rata", range=[3.5, 5.0], row=2, col=1)
fig.update_xaxes(title_text="Tahun", dtick=2, row=2, col=1)
tata(fig, "PB1. Jumlah ulasan dan rating rata-rata per tahun (Amazon Fashion)", 900, 650)
simpan(fig, "pb1_tren_tahunan")

# ---------------------------------------------------------------- PB1 bulanan
bulanan = [
    33450, 26903, 30902, 30523, 29496, 31040, 29910, 33827, 26618, 30261, 28355, 34399,  # 2018
    37182, 27308, 29435, 28473, 32520, 37683, 43244, 33866, 27583, 30508, 30028, 50214,  # 2019
    45157, 32524, 21065, 12933, 17349, 20934, 27697, 25710, 23387, 26618, 24127, 31691,  # 2020
    31419, 26699, 31754, 30158, 27469, 26745, 28270, 24062, 20050, 20508, 17712, 21128,  # 2021
    20762, 14540, 15177, 13929, 14335, 13589, 14461, 14258, 11574, 13877, 12538, 12412,  # 2022
]
bln = pd.DataFrame({"tanggal": pd.date_range("2018-01-01", periods=60, freq="MS"),
                    "jumlah": bulanan})

fig = go.Figure(go.Scatter(x=bln.tanggal, y=bln.jumlah, mode="lines",
                           line=dict(color=BIRU, width=2.5), name="Jumlah ulasan",
                           hovertemplate="%{x|%b %Y}: %{y:,} ulasan<extra></extra>"))
fig.add_annotation(x="2019-12-01", y=50214, text="Des 2019<br>50.214",
                   showarrow=True, arrowhead=2, ax=-70, ay=0)
fig.add_annotation(x="2020-04-01", y=12933, text="April 2020<br>12.933",
                   showarrow=True, arrowhead=2, ax=70, ay=25)
fig.update_yaxes(title_text="Jumlah ulasan", tickformat=",d", range=[10000, 52000])
fig.update_xaxes(dtick="M12", tickformat="%Y")
tata(fig, "PB1. Jumlah ulasan per bulan, 2018-2022", 1000, 450)
simpan(fig, "pb1_tren_bulanan_2018_2022")

# ---------------------------------------------------------------- PB2 distribusi
rating = [1, 2, 3, 4, 5]
jumlah = [299737, 171606, 243046, 348702, 1410210]
persen = [12.12, 6.94, 9.83, 14.10, 57.02]

fig = go.Figure(go.Bar(
    x=rating, y=jumlah, marker_color=BIRU,
    text=[f"{p:.2f}%".replace(".", ",") for p in persen], textposition="outside",
    hovertemplate="Bintang %{x}: %{y:,} ulasan<extra></extra>"))
fig.update_xaxes(title_text="Rating (bintang)", dtick=1)
fig.update_yaxes(title_text="Jumlah ulasan", tickformat=",d", range=[0, 1_600_000])
tata(fig, "PB2. Distribusi rating", 750, 480)
simpan(fig, "pb2_distribusi_rating")

# ---------------------------------------------------------------- PB2 verified
tidak = [18773, 10698, 16756, 27598, 87657]
ver = [280964, 160908, 226290, 321104, 1322553]
p_tidak = [round(x * 100 / sum(tidak), 1) for x in tidak]
p_ver = [round(x * 100 / sum(ver), 1) for x in ver]

fig = go.Figure()
fig.add_trace(go.Bar(x=rating, y=p_tidak, name=f"Tidak terverifikasi ({sum(tidak):,})".replace(",", "."),
                     marker_color=ABU, texttemplate="%{y:.1f}", textposition="outside"))
fig.add_trace(go.Bar(x=rating, y=p_ver, name=f"Terverifikasi ({sum(ver):,})".replace(",", "."),
                     marker_color=BIRU, texttemplate="%{y:.1f}", textposition="outside"))
fig.update_layout(barmode="group")
fig.update_xaxes(title_text="Rating (bintang)", dtick=1)
fig.update_yaxes(title_text="Persen ulasan dalam kelompok", range=[0, 65])
tata(fig, "PB2. Sebaran rating: pembelian terverifikasi vs tidak", 900, 500)
simpan(fig, "pb2_verified_vs_tidak")

# ---------------------------------------------------------------- PB3
help_tanpa = [0.5074, 0.4332, 0.4310, 0.4511, 0.3843]
help_gambar = [1.9255, 1.7804, 2.1466, 3.2745, 3.0590]
vote_tanpa = [21.78, 20.06, 19.79, 19.59, 16.25]
vote_gambar = [39.85, 39.92, 43.71, 50.24, 47.71]


def grup(y_tanpa, y_gambar, judul, sumbu_y, nama, fmt, rentang):
    fig = go.Figure()
    fig.add_trace(go.Bar(x=rating, y=y_tanpa, name="Tanpa gambar", marker_color=ABU,
                         texttemplate=fmt, textposition="outside"))
    fig.add_trace(go.Bar(x=rating, y=y_gambar, name="Dengan gambar", marker_color=ORANYE,
                         texttemplate=fmt, textposition="outside"))
    fig.update_layout(barmode="group")
    fig.update_xaxes(title_text="Rating (bintang)", dtick=1)
    fig.update_yaxes(title_text=sumbu_y, range=rentang)
    tata(fig, judul, 900, 500)
    simpan(fig, nama)


grup(help_tanpa, help_gambar,
     "PB3. Rata-rata helpful vote menurut rating dan ada tidaknya gambar",
     "Rata-rata helpful vote per ulasan", "pb3_helpful_rating_gambar", "%{y:.2f}", [0, 3.7])
grup(vote_tanpa, vote_gambar,
     "PB3. Proporsi ulasan yang mendapat helpful vote",
     "Persen ulasan yang mendapat minimal 1 vote", "pb3_persen_ada_vote", "%{y:.1f}", [0, 58])

# ---------------------------------------------------------------- PB4
produk = pd.DataFrame({
    "asin": ["B09TXZHKLG", "B09KHSM7BB", "B09M6X79V9", "B07GKLQ5KV", "B09H6MXJ71",
             "B084RYPGXN", "B09WJSHQFL", "B09QFJGKM5", "B07CQ84KLT", "B07JWLTCLX",
             "B07BM9GWG7", "B0BVMLJTFS", "B0C4WSH5LC", "B0045H0L1W", "B09Y3TXYF1",
             "B08F1V3KB9", "B07VPGY6FX", "B01GKAEC6Q", "B0C3G9447V", "B06W57G8QX"],
    "jumlah": [7461, 6303, 4052, 3608, 3115, 2687, 2489, 2375, 2111, 2090,
               1951, 1648, 1599, 1563, 1532, 1400, 1396, 1377, 1349, 1292],
    "rating": [4.41, 4.391, 3.827, 4.35, 4.461, 4.613, 4.386, 3.898, 3.943, 4.089,
               4.026, 4.333, 4.099, 3.717, 4.592, 4.431, 3.867, 4.388, 4.005, 4.492],
})
RATA2 = 3.969  # rating rata-rata seluruh ulasan
# Produk berating di bawah rata-rata diberi warna oranye supaya mudah terlihat
warna = [ORANYE if r < RATA2 else BIRU for r in produk.rating]
label = [f"{j:,}".replace(",", ".") + " (rating " + f"{r:.2f}".replace(".", ",") + ")"
         for j, r in zip(produk.jumlah, produk.rating)]

fig = go.Figure(go.Bar(
    x=produk.jumlah, y=produk.asin, orientation="h", marker_color=warna,
    text=label,
    textposition="outside", cliponaxis=False,
    hovertemplate="%{y}: %{x:,} ulasan<extra></extra>"))
fig.update_yaxes(autorange="reversed", title_text="")
fig.update_xaxes(title_text="Jumlah ulasan", tickformat=",d", range=[0, 10500])
tata(fig, "PB4. 20 produk dengan ulasan terbanyak (kode parent_asin)<br>"
          "<sup>Oranye = rating di bawah rata-rata keseluruhan (3,97)</sup>", 950, 700)
simpan(fig, "pb4_produk_terbanyak")

print("Selesai. Lihat folder:", OUT)
