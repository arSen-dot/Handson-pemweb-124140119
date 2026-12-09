# API KRS — Tugas Praktikum Minggu 11 (Pertemuan 11)

FastAPI untuk daftar mata kuliah (KRS), mata kuliah IF25-22014
Pengembangan Aplikasi Web, Teknik Informatika ITERA.

- **Nama:** Reksa Ariel Saputra
- **NIM:** 124140119
- **Sumber materi:** Sesi 61 "Kerangka Kerja FastAPI", portal Kuliah Pak Habib
  (materi-fastapi-pertemuan-11.pdf). Data masih di list Python;
  PostgreSQL baru masuk Pertemuan 12.

## Menjalankan server

```bash
python -m venv venv
venv\Scripts\activate        # Windows (di laptop)
# source venv/bin/activate   # Linux / macOS
pip install -r requirements.txt
fastapi dev main.py
```

Server jalan di `http://localhost:8000`, reload otomatis tiap file disimpan.
Jangan jalankan dengan `python main.py` — itu hanya membuat objek `app`
lalu program selesai tanpa server yang mendengarkan. Alternatif resmi:
`uvicorn main:app`.

Buka `http://localhost:8000/docs` — dokumentasi interaktif sekaligus alat
uji utama: klik endpoint → **Try it out** → isi parameter/body → **Execute**.

## Endpoint

| Metode | Path | Hasil |
| --- | --- | --- |
| GET | `/` | `{"pesan": "API KRS berjalan"}` |
| GET | `/matkul` | Daftar matkul; `?sks=3` menyaring, `?batas=2` memotong. Batas bawaan **14** (= 5 + digit terakhir NIM 9) |
| GET | `/matkul/cari?q=basis` | Cari berdasarkan nama (case-insensitive) |
| GET | `/matkul/{kode}` | Satu matkul, atau **404** "Matkul tidak ditemukan" |
| GET | `/halo/{nama}` | `{"pesan": "Halo, <nama>!"}` |
| POST | `/matkul` | Tambah matkul → **201**; kode duplikat → **409**; body salah → **422** |
| PUT | `/matkul/{kode}` | Ubah matkul → **200**; kode tidak ada → **404** |
| DELETE | `/matkul/{kode}` | Hapus → **204** (tanpa body); kode tidak ada → **404** |

Model body POST/PUT (`MatkulIn`):

```json
{ "kode": "IF25-22019", "nama": "Sistem Operasi", "sks": 3 }
```

- `kode` harus cocok pola `^IF\d{2}-\d{5}$` (IF + 2 angka + `-` + 5 angka)
- `nama` minimal 3 karakter
- `sks` bilangan bulat 1–6

## Menguji di /docs (langkah demi langkah)

1. **GET `/matkul`** — Execute tanpa parameter: 4 matkul kembali (batas
   bawaan 14, jadi tidak ada yang terpotong). Coba `sks=3` → 3 matkul;
   `sks=2` → 1 matkul (Kerja Praktik).
2. **GET `/matkul?sks=tiga`** — 422. Lihat `detail[0].loc = ["query",
   "sks"]`: FastAPI menolak sebelum fungsi dijalankan, karena type hint
   `sks: int` tidak bisa mengubah "tiga" jadi angka.
3. **GET `/matkul/IF25-22014`** → 200. **GET `/matkul/IF25-99999`** →
   404 "Matkul tidak ditemukan".
4. **GET `/matkul/cari?q=basis`** → 1 hasil (Basis Data). Perhatikan:
   route ini ditulis **sebelum** `/matkul/{kode}` di `main.py` — kalau
   dibalik, kata "cari" ditangkap sebagai kode dan berakhir 404.
5. **POST `/matkul`** dengan body benar → 201 beserta `id` baru.
   Kirim lagi body yang sama → 409 "Kode sudah ada".
6. **Empat body salah** (masing-masing → 422, dan list tidak berubah):
   - tanpa `nama`
   - `"kode": "XX-123"` (pola salah)
   - `"sks": "tiga"` (teks, bukan angka)
   - `"sks": 9` (melebihi 6)
7. **PUT `/matkul/IF25-99999`** → 404. **DELETE `/matkul/IF25-21012`**
   → 204; hapus lagi → 404.

## Menjalankan test otomatis

```bash
pytest -v
```

24 test (pytest + TestClient) — daftar, filter, 422, detail 404, cari,
halo, POST 201/409/422, PUT 404, DELETE 204→404, dan CORS. Setiap test
mendapat state data segar (fixture mengembalikan list ke seed awal),
jadi urutan test tidak memengaruhi hasil.

## Menyambungkan halaman KRS Pertemuan 7 (Next.js)

Halaman KRS di `http://localhost:3000` memanggil API ini. Sebelum CORS
dipasang, browser memblokir respons walau tab Network menunjukkan 200
("Blocked by CORS Policy"), karena `localhost:3000` dan `localhost:8000`
adalah origin yang berbeda. Obatnya di `main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Contoh fetch daftar matkul dari halaman KRS:

```js
const res = await fetch("http://localhost:8000/matkul");
const matkul = await res.json();
```

## Menampilkan pesan 422 di dekat kolom yang salah

Saat POST gagal validasi, FastAPI membalas 422 dengan `detail` yang
menunjuk kolomnya — contoh untuk `sks` berisi teks:

```json
{ "detail": [{ "loc": ["body", "sks"],
               "msg": "Input should be a valid integer",
               "type": "int_parsing" }] }
```

Di formulir Next.js, baca `loc` untuk tahu kolomnya dan `msg` untuk
pesannya, lalu tampilkan di bawah kolom itu (bukan pesan umum di atas
formulir):

```js
if (res.status === 422) {
  const { detail } = await res.json();
  // detail[0].loc = ["body", "sks"]  -> kolom "sks" yang salah
  // detail[0].msg                    -> pesan kesalahannya
  setFieldError(detail[0].loc[1], detail[0].msg);
}
```

`loc[1]` adalah nama kolomnya (`"sks"`, `"nama"`, atau `"kode"`).
Kalau ada beberapa kolom salah sekaligus, `detail` berisi satu entri
per kolom — ulangi untuk semuanya, bukan hanya `detail[0]`.
