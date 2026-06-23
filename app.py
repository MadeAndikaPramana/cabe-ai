import re
import os
from groq import Groq
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(title="CaBe API", version="1.0.0")

groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY"))


def generate_response(instruction, max_retries=3):
    for attempt in range(max_retries):
        try:
            response = groq_client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": instruction}],
                max_tokens=600,
                temperature=0.8,
                top_p=0.9,
            )
            result = response.choices[0].message.content.strip()
            if result:
                return result
        except Exception as e:
            print(f"[retry {attempt+1}] Groq error: {e}")

    return (
        "Kamu perlu memperkuat beberapa aspek profil beasiswamu sebelum mendaftar.\n"
        "Langkah yang perlu dilakukan:\n"
        "1. Tingkatkan nilai akademik secara konsisten melalui konsultasi rutin dengan guru atau dosen.\n"
        "2. Ikuti minimal satu kompetisi atau lomba untuk membangun rekam jejak prestasi.\n"
        "3. Siapkan dokumen pendukung seperti surat rekomendasi dan CV yang terstruktur."
    )


def hitung_skor_kesiapan(profil):
    detail = {}

    skor_ak = (profil["ipk"] / 4.0) * 100 if "ipk" in profil else profil.get("rapor", 0)
    detail["akademik"] = round(skor_ak * 0.40, 2)

    fin = profil.get("finansial", {})
    skor_fin = 0
    skor_fin += {"< 1 juta": 40, "1-3 juta": 30, "3-5 juta": 20}.get(fin.get("penghasilan", "> 5 juta"), 10)
    skor_fin += 25 if fin.get("bantuan_sosial") == "ada" else 0
    skor_fin += {"> 4": 20, "3-4": 15, "1-2": 10}.get(fin.get("tanggungan", "1-2"), 10)
    skor_fin += {"tidak tetap": 15, "informal": 10, "tetap": 5}.get(fin.get("pekerjaan_ortu", "tetap"), 5)
    detail["finansial"] = round((skor_fin / 100) * 25, 2)

    na = profil.get("non_akademik", {})
    skor_na = 0
    skor_na += {"internasional": 50, "nasional": 45, "provinsi": 35, "sekolah": 25}.get(na.get("level_prestasi"), 0)
    skor_na += {"> 3": 10, "2-3": 7, "1": 5}.get(na.get("jumlah_prestasi"), 0)
    skor_na += {"ketua / leader": 30, "pengurus aktif": 20, "anggota": 10}.get(na.get("organisasi"), 0)
    skor_na += {"aktif (>2 kegiatan)": 10, "pernah ikut": 5}.get(na.get("aktivitas_tambahan"), 0)
    detail["non_akademik"] = round((skor_na / 100) * 25, 2)

    dok = profil.get("dokumen", [])
    skor_dok = 0
    if "rekomendasi" in dok: skor_dok += 80
    if "cv" in dok: skor_dok += 10
    if "sertifikat khusus" in dok: skor_dok += 10
    detail["dokumen"] = round((skor_dok / 100) * 5, 2)

    mot = profil.get("motivasi", {})
    skor_mot = 0
    skor_mot += {"sudah jelas dan spesifik": 40, "sudah ada gambaran": 25, "belum yakin": 10}.get(mot.get("tujuan_studi"), 0)
    skor_mot += {"sudah jelas": 40, "masih umum": 25, "belum ada": 10}.get(mot.get("tujuan_karir"), 0)
    skor_mot += {"sangat sesuai": 20, "cukup sesuai": 10, "belum sesuai / belum tahu": 0}.get(mot.get("keterkaitan"), 0)
    detail["motivasi"] = round((skor_mot / 100) * 5, 2)

    skor_total = sum(detail.values())
    if skor_total >= 80:
        kat = "Siap"
    elif skor_total >= 60:
        kat = "Perlu sedikit persiapan"
    else:
        kat = "Perlu persiapan lebih"

    return {"skor": round(skor_total, 2), "kategori": kat, "detail": detail}


def analisis_gap(profil):
    gap = []
    kelebihan = []

    ipk = profil.get("ipk", 0)
    if ipk < 2.75:
        gap.append("kemampuan akademik masih perlu ditingkatkan")
    else:
        kelebihan.append("memiliki performa akademik yang baik")

    fin = profil.get("finansial", {})
    if (
        fin.get("penghasilan") in ["3-5 juta", "> 5 juta"]
        and fin.get("bantuan_sosial") != "ada"
        and fin.get("tanggungan") == "1-2"
    ):
        gap.append("kondisi finansial belum terlalu mendukung")
    else:
        kelebihan.append("kondisi finansial cukup mendukung peluang beasiswa")

    na = profil.get("non_akademik", {})
    if na.get("level_prestasi") in ["sekolah", None] or na.get("jumlah_prestasi") == "1":
        gap.append("prestasi lomba masih perlu ditingkatkan")
    else:
        kelebihan.append("memiliki prestasi yang cukup baik")

    if na.get("organisasi") in ["anggota", None]:
        gap.append("keaktifan organisasi masih kurang")
    else:
        kelebihan.append("aktif dalam kegiatan organisasi")

    if na.get("aktivitas_tambahan") in ["pernah ikut", None]:
        gap.append("aktivitas tambahan masih minim")
    else:
        kelebihan.append("cukup aktif dalam kegiatan tambahan")

    dok = profil.get("dokumen", [])
    if "rekomendasi" not in dok or "cv" not in dok:
        gap.append("dokumen pendukung beasiswa belum lengkap")
    else:
        kelebihan.append("dokumen pendukung sudah cukup lengkap")

    mot = profil.get("motivasi", {})
    if mot.get("tujuan_studi") == "belum yakin" or mot.get("tujuan_karir") == "belum ada":
        gap.append("tujuan studi dan karir belum cukup jelas")
    else:
        kelebihan.append("memiliki arah studi dan karir yang jelas")

    return {"kelebihan": kelebihan, "gap": gap}


class ProfilInput(BaseModel):
    nama: str
    ipk: Optional[float] = None
    rapor: Optional[float] = None
    finansial: dict
    non_akademik: dict
    dokumen: List[str]
    motivasi: dict


@app.get("/")
def root():
    return {"status": "ok", "service": "CaBe API", "version": "1.0.0"}


@app.post("/readiness-score")
def readiness_score(data: ProfilInput):
    profil = data.dict()
    hasil_skor = hitung_skor_kesiapan(profil)
    hasil_gap = analisis_gap(profil)

    if not hasil_gap["gap"]:
        saran = (
            "Profil kamu sudah sangat kuat untuk mendaftar beasiswa.\n"
            "Langkah yang perlu dilakukan:\n"
            "1. Siapkan semua dokumen pendaftaran jauh sebelum deadline.\n"
            "2. Riset beasiswa yang paling sesuai dengan jurusan dan rencana karirmu.\n"
            "3. Latih kemampuan wawancara dan penulisan motivation letter."
        )
    else:
        instruction = (
            f"Profil Mahasiswa:\n"
            f"Nama: {data.nama}\n"
            f"Tingkat Kesiapan: {hasil_skor['kategori']}\n\n"
            f"Kelebihan:\n"
            f"{', '.join(hasil_gap['kelebihan'])}\n\n"
            f"Gap:\n"
            f"{', '.join(hasil_gap['gap'])}\n\n"
            f"ATURAN:\n"
            f"- Jangan memberikan pujian tambahan\n"
            f"- Hanya gunakan informasi pada bagian Kelebihan dan Gap\n"
            f"- Jangan menambahkan analisis baru\n"
            f"- Jangan menyebut kekurangan di luar Gap\n"
            f"- Jangan memberi saran untuk aspek yang sudah baik\n"
            f"- Fokus pada area yang perlu ditingkatkan\n"
            f"- Sesuaikan nada dengan Tingkat Kesiapan yang diberikan\n"
            f"- Output harus terdiri dari:\n"
            f"  1. Ringkasan evaluasi (1-2 kalimat), dimulai dengan 'Kamu'\n"
            f"  2. Tulis 'Langkah yang perlu dilakukan:'\n"
            f"  3. 3 langkah peningkatan konkret, format: '1. ...' '2. ...' '3. ...'\n"
            f"- Jangan gunakan markdown bold (**text**)\n"
            f"- Jangan menyebut angka skor\n"
            f"- Gunakan bahasa Indonesia formal dan singkat\n"
        )
        raw = generate_response(instruction)
        saran = re.sub(r'\*\*(.*?)\*\*', r'\1', raw)
        saran = re.sub(r'\*(.*?)\*', r'\1', saran)

    return {
        "nama": data.nama,
        "skor": hasil_skor["skor"],
        "kategori": hasil_skor["kategori"],
        "detail_skor": hasil_skor["detail"],
        "kelebihan": hasil_gap["kelebihan"],
        "gap": hasil_gap["gap"],
        "saran_peningkatan": saran
    }