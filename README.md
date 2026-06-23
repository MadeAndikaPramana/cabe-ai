# CaBe AI — Cari Beasiswa

API berbasis AI untuk membantu siswa SMA/SMK Indonesia menemukan beasiswa yang sesuai dan mengevaluasi kesiapan pendaftaran mereka.

Bagian dari Capstone Project AI Development B10 — Infinite Learning / NUSARA.
SDG 10: Reduced Inequalities.

---

## Endpoints

### `GET /`
Health check.

### `POST /readiness-score`
Menghitung skor kesiapan beasiswa berdasarkan profil siswa dan memberikan saran peningkatan.

**Request body:**
```json
{
  "nama": "Budi",
  "ipk": 3.5,
  "finansial": {
    "penghasilan": "1-3 juta",
    "bantuan_sosial": "ada",
    "tanggungan": "> 4",
    "pekerjaan_ortu": "tidak tetap"
  },
  "non_akademik": {
    "level_prestasi": "nasional",
    "jumlah_prestasi": "2-3",
    "organisasi": "ketua / leader",
    "aktivitas_tambahan": "aktif (>2 kegiatan)"
  },
  "dokumen": ["rekomendasi", "cv"],
  "motivasi": {
    "tujuan_studi": "sudah jelas dan spesifik",
    "tujuan_karir": "sudah jelas",
    "keterkaitan": "sangat sesuai"
  }
}
```

**Response:**
```json
{
  "nama": "Budi",
  "skor": 87.5,
  "kategori": "Siap",
  "detail_skor": { ... },
  "kelebihan": [ ... ],
  "gap": [ ... ],
  "saran_peningkatan": "..."
}
```

### `POST /recommend`
Merekomendasikan beasiswa berdasarkan jenjang dan minat siswa.

**Request body:**
```json
{
  "jenjang": "S1",
  "minat": "teknik informatika",
  "preferensi_manfaat": ["uang saku", "biaya kuliah"],
  "top_k": 5
}
```

**Response:**
```json
{
  "query": "S1 teknik informatika uang saku biaya kuliah",
  "results": [
    {
      "nama": "...",
      "pemberi": "...",
      "jenjang": "...",
      "manfaat": "...",
      "deadline": "...",
      "link": "...",
      "skor_kecocokan": 0.85
    }
  ]
}
```

---

## Tech Stack

- **FastAPI** — REST API framework
- **Groq API** (`llama-3.1-8b-instant`) — LLM generation untuk saran peningkatan
- **Rule-based scoring** — Perhitungan skor kesiapan beasiswa
- **Content-based filtering** — Rekomendasi beasiswa berbasis profil
- **HuggingFace Spaces** — Deployment (Docker, CPU Basic)

---

## Deployment

API live di HuggingFace Spaces:
`https://huggingface.co/spaces/Andika121/cabe-api`

### Environment Variables
| Variable | Keterangan |
|---|---|
| `GROQ_API_KEY` | API key dari [console.groq.com](https://console.groq.com) |

---

## Model

Fine-tuned model tersedia di HuggingFace Hub:
`Andika121/cabe-readiness-v6`

Base model: Qwen2.5-1.5B-Instruct, fine-tuned via QLoRA.

---

## Struktur Repo

```
cabe-ai/
├── app.py
├── requirements.txt
├── Dockerfile
├── notebooks/
│   └── Model_V6.ipynb
└── README.md
```
