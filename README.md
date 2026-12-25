# Flight Price Analytics: Tiket Domestik dari Jakarta

Capstone Data Analytics & ML dengan CRISP-DM. Data: snapshot harga terbaik Tiket.com (Des 2022 – Feb 2023), 45.438 baris, 29 destinasi.

## Hasil utama
- Median termurah: YIA, PLM, SRG. Termahal: MKQ, DJJ, BIK.
- Harga relatif memuncak 17–21 April 2023 (diduga Lebaran).
- MAE data uji: harga terakhir Rp152 ribu, Random Forest Rp170 ribu, median rute Rp214 ribu.
- **Keputusan:** model tidak dipakai untuk estimasi di aplikasi.

## Menjalankan
    pip install -r requirements.txt
    jupyter notebook            # jalankan notebooks/01 sampai 06 berurutan
    streamlit run app/streamlit_app.py

`data/raw/` tidak diunggah ke GitHub. Letakkan `tiketcom_bestprice.csv` di sana sebelum menjalankan notebook.

## Struktur
`notebooks/` analisis, `src/` preprocessing, `app/` dashboard, `models/` model eksperimen, `data/` data.

## Keterbatasan
Data historis, satu kota asal, tanpa maskapai/transit/jam terbang, snapshot tidak teratur.
