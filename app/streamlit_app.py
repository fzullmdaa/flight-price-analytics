from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title='Flight Price Analytics', page_icon='✈️', layout='wide')
DATA = Path(__file__).resolve().parents[1] / 'data' / 'processed' / 'flight_prices_clean.csv'


@st.cache_data
def load():
    return pd.read_csv(DATA, parse_dates=['extract_timestamp', 'depart_date'])


def rp(x):
    return f'Rp{x:,.0f}'.replace(',', '.')


def summary(d):
    t = d.groupby('destination').best_price.agg(['count', 'min', 'median', 'mean', 'max', 'std'])
    t['variasi_%'] = 100 * t['std'] / t['mean']
    return t.drop(columns='std').sort_values('median').round(0)


df = load()
st.sidebar.title('✈️ Flight Price')
page = st.sidebar.radio('Halaman', ['Overview', 'Price Analytics', 'Route Comparison',
                                    'Snapshot Analysis', 'Insights & Recommendations'])
st.warning('Data historis (pengambilan Des 2022 – Feb 2023) dari Tiket.com. Bukan harga saat ini.')
st.title('Flight Price Analytics & Travel Planning Dashboard')

if page == 'Overview':
    st.write('Analisis harga terbaik tiket domestik dari Jakarta (JKTC) untuk membandingkan rute '
             'dan memahami perubahan harga antar waktu pengambilan data.')
    a, b, c = st.columns(3)
    a.metric('Total data', f'{len(df):,}'.replace(',', '.'))
    b.metric('Total rute', df.destination.nunique())
    c.metric('Waktu pengambilan', df.extract_timestamp.nunique())
    st.write(f'Periode pengambilan: **{df.extract_timestamp.min():%d %b %Y} – {df.extract_timestamp.max():%d %b %Y}**')
    st.write(f'Tanggal berangkat: **{df.depart_date.min():%d %b %Y} – {df.depart_date.max():%d %b %Y}**')
    st.caption('43 baris anomali (keberangkatan 2024) dikeluarkan.')

elif page == 'Price Analytics':
    dest = st.multiselect('Destinasi (kosong = semua)', sorted(df.destination.unique()))
    lo, hi = df.depart_date.min().date(), df.depart_date.max().date()
    rng = st.date_input('Tanggal berangkat', (lo, hi), min_value=lo, max_value=hi)
    snaps = sorted(df.extract_timestamp.unique())
    pick = st.multiselect('Waktu pengambilan (kosong = semua)', snaps,
                          format_func=lambda t: f'{pd.Timestamp(t):%d %b %Y %H:%M}')
    d = df
    if dest:
        d = d[d.destination.isin(dest)]
    if len(rng) == 2:
        d = d[d.depart_date.between(pd.Timestamp(rng[0]), pd.Timestamp(rng[1]))]
    if pick:
        d = d[d.extract_timestamp.isin(pick)]
    if d.empty:
        st.info('Tidak ada data untuk filter ini.')
        st.stop()
    for col, (label, val) in zip(st.columns(4), [('Rata-rata', d.best_price.mean()), ('Median', d.best_price.median()),
                                                 ('Minimum', d.best_price.min()), ('Maksimum', d.best_price.max())]):
        col.metric(label, rp(val))
    st.plotly_chart(px.bar(summary(d).reset_index(), x='destination', y='median', title='Median harga per destinasi'))
    st.plotly_chart(px.histogram(d, x='best_price', nbins=50, title='Distribusi harga'))
    trend = d.groupby('extract_timestamp', as_index=False).best_price.median()
    st.plotly_chart(px.line(trend, x='extract_timestamp', y='best_price', markers=True, title='Median per snapshot'))
    st.caption('Cakupan tanggal tiap snapshot berbeda, jadi garis ini bukan bukti harga naik atau turun. '
               'Untuk perbandingan yang adil, buka Snapshot Analysis.')

elif page == 'Route Comparison':
    dest = st.multiselect('Pilih destinasi', sorted(df.destination.unique()), default=['DPS', 'JOG', 'SUB'])
    budget = st.number_input('Anggaran maksimum sekali jalan (Rp)', 300_000, 6_000_000, 1_000_000, 100_000)
    month = st.selectbox('Bulan berangkat (2023)', ['Semua'] + list(range(1, 8)))
    d = df if month == 'Semua' else df[df.departure_month == month]
    if dest:
        sel = d[d.destination.isin(dest)]
        st.dataframe(summary(sel))
        st.plotly_chart(px.box(sel, x='destination', y='best_price', title='Variasi harga'))
    st.subheader('Destinasi dengan median dalam anggaran')
    t = summary(d)
    fit = t[t['median'] <= budget]
    if fit.empty:
        st.info('Tidak ada destinasi dengan median dalam anggaran ini.')
    else:
        st.dataframe(fit)

elif page == 'Snapshot Analysis':
    st.write('Riwayat harga untuk rute **dan** tanggal berangkat yang sama.')
    st.info('Estimasi harga tidak disediakan: model uji kalah dari harga terakhir yang teramati.')
    dest = st.selectbox('Destinasi', sorted(df.destination.unique()))
    d = df[df.destination == dest]
    date = st.selectbox('Tanggal berangkat', sorted(d.depart_date.unique()),
                        format_func=lambda t: f'{pd.Timestamp(t):%d %b %Y}')
    h = d[d.depart_date == date].sort_values('extract_timestamp')
    a, b, c = st.columns(3)
    a.metric('Pengamatan terakhir', rp(h.best_price.iloc[-1]))
    b.metric('Terendah teramati', rp(h.best_price.min()))
    c.metric('Jumlah pengamatan', len(h))
    st.caption(f'Terakhir diamati {h.extract_timestamp.iloc[-1]:%d %b %Y}.')
    st.plotly_chart(px.line(h, x='extract_timestamp', y='best_price', markers=True))

else:
    t = summary(df)
    a, b = st.columns(2)
    a.subheader('Relatif murah')
    a.dataframe(t.head(5)[['median']])
    b.subheader('Relatif mahal')
    b.dataframe(t.tail(5)[['median']].iloc[::-1])
    st.markdown('''
**Pola**
- Harga relatif memuncak pada 17–21 April 2023 (diduga terkait Lebaran).
- Untuk rute dan tanggal yang sama, harga pada periode data cenderung turun. Ini **bukan** saran untuk membeli mepet.

**Rekomendasi**
- Pakai median rute untuk menyusun anggaran awal, lalu cek harga terkini sebelum membeli.

**Keterbatasan**
- Satu kota asal, satu sumber, tanpa maskapai, transit, jam terbang, atau sisa kursi.
- Snapshot tidak teratur dan hanya mencakup sekitar enam minggu.
- Model estimasi tidak dipakai karena kinerjanya belum memadai.
''')
