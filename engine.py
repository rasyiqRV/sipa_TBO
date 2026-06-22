import re
import random
import string
import difflib
from datetime import datetime
from FSM import FSMachine, State

# =============================================================
#  POLA REGULAR EXPRESSION (validasi input)
# =============================================================
REGEX = {
    "nik": re.compile(r"^\d{16}$"),
    "hp": re.compile(r"^(08|628|\+628)\d{8,11}$"),
    "email": re.compile(r"^[\w.+\-]+@[\w\-]+\.[a-zA-Z]{2,}$"),
    "tiket": re.compile(r"^(KTP|KK|AKTA|PINDAH|LPR)-\d{8}-\d{4}$"),
    "nama": re.compile(r"^[A-Za-z][A-Za-z.,'\-\s]{2,60}$"),
}

# =============================================================
#  NORMALISASI BAHASA (slang / singkatan -> bentuk baku)
# =============================================================
NORMALISASI = {
    "gk": "tidak", "gak": "tidak", "ga": "tidak", "ngga": "tidak", "nggak": "tidak",
    "enggak": "tidak", "engga": "tidak", "kagak": "tidak", "ndak": "tidak", "tdk": "tidak",
    "iya": "ya", "iyaa": "ya", "yoi": "ya", "yup": "ya", "yap": "ya", "yes": "ya", "yep": "ya",
    "ok": "oke", "sip": "oke", "siap": "oke", "betul": "benar",
    "thx": "terimakasih", "tx": "terimakasih", "makasih": "terimakasih",
    "mksh": "terimakasih", "trims": "terimakasih", "tengkyu": "terimakasih",
    "ektp": "ktp", "e-ktp": "ktp",
    "almt": "alamat", "alamt": "alamat",
    "info": "informasi", "dftr": "daftar", "daptar": "daftar",
    "ngadu": "pengaduan", "mengadu": "pengaduan", "melapor": "lapor",
    "ngecek": "cek", "cekk": "cek",
    "dmn": "dimana", "gmn": "bagaimana", "gimana": "bagaimana",
    "brp": "berapa", "brapa": "berapa", "kpn": "kapan",
    "yg": "yang", "sy": "saya", "sya": "saya", "aku": "saya",
    "dgn": "dengan", "utk": "untuk", "tlg": "tolong", "tlong": "tolong",
    "wa": "whatsapp", "telp": "telepon", "tlp": "telepon",
}

# =============================================================
#  KAMUS INTENT (keyword & frasa)
# =============================================================
INTENT_KEYWORDS = {
    "ajukan_ktp": ["daftar ktp", "pengajuan ktp", "ajukan ktp", "buat ktp", "bikin ktp",
                   "mau ktp", "proses ktp", "permohonan ktp"],
    "ajukan_kk": ["daftar kk", "pengajuan kk", "ajukan kk", "buat kk", "bikin kk",
                  "kartu keluarga baru", "permohonan kk"],
    "ajukan_akta": ["daftar akta", "pengajuan akta", "ajukan akta", "buat akta", "bikin akta",
                    "permohonan akta", "akta kelahiran baru"],
    "ajukan_pindah": ["surat pindah", "pindah domisili", "pindah alamat", "ajukan pindah",
                      "pengajuan pindah", "mutasi penduduk", "pindahan", "pindah"],
    "info_ktp": ["informasi ktp", "syarat ktp", "prosedur ktp", "cara buat ktp", "ktp",
                 "kartu tanda penduduk"],
    "info_kk": ["informasi kk", "syarat kk", "prosedur kk", "cara buat kk", "kartu keluarga", "kk"],
    "info_akta": ["informasi akta", "syarat akta", "cara buat akta", "akta kelahiran", "akta",
                  "akta lahir"],
    "pengaduan": ["pengaduan", "aduan", "lapor", "laporan", "keluhan", "complaint",
                  "jalan rusak", "lampu mati", "sampah", "drainase", "banjir", "selokan"],
    "cek_status": ["cek status", "cek tiket", "status pengajuan", "status laporan",
                   "lihat status", "periksa tiket", "lacak", "tracking", "pantau",
                   "sudah sampai mana", "nomor tiket"],
    "layanan": ["layanan apa", "bisa apa", "daftar layanan", "menu layanan", "fitur",
                "apa saja", "kamu bisa apa", "apa yang bisa"],
    # --- sub-topik tanya-jawab (knowledge base) ---
    "faq_jam": ["jam buka", "jam pelayanan", "jam kerja", "jam operasional", "jam tutup",
                "kapan buka", "kapan tutup", "jadwal pelayanan", "jam layanan"],
    "faq_biaya": ["biaya", "tarif", "bayar", "gratis", "harga", "pungutan", "berapa biaya"],
    "faq_lokasi": ["lokasi kantor", "alamat kantor", "dimana kantor", "kantor dimana",
                   "lokasi pelayanan", "tempat pelayanan", "di mana"],
    "faq_durasi": ["berapa lama", "lama proses", "durasi", "waktu proses", "kapan jadi",
                   "kapan selesai", "berapa hari", "estimasi waktu"],
    "faq_kontak": ["kontak", "hubungi", "telepon", "nomor telepon", "whatsapp", "call center",
                   "narahubung", "email", "no hp kantor"],
    "faq_online": ["online", "daring", "dari rumah", "tanpa datang", "lewat website",
                   "lewat aplikasi", "tanpa antre", "harus datang"],
    "faq": ["faq", "pertanyaan", "tanya", "persyaratan umum", "ketentuan", "informasi umum"],
}

PRIORITY = [
    "cek_status", "pengaduan",
    "ajukan_ktp", "ajukan_kk", "ajukan_akta", "ajukan_pindah",
    "faq_jam", "faq_biaya", "faq_durasi", "faq_lokasi", "faq_kontak", "faq_online",
    "info_ktp", "info_kk", "info_akta",
    "layanan", "faq",
]

# Token konfirmasi & perintah global
YA_WORDS = {"ya", "oke", "benar", "setuju", "lanjut", "kirim", "submit", "konfirmasi",
            "yakin", "betul", "sip"}
TIDAK_WORDS = {"tidak", "no", "salah", "bukan", "jangan"}
BATAL_WORDS = {"batal", "cancel", "keluar", "stop", "berhenti", "batalkan"}
MENU_WORDS = {"menu", "kembali", "beranda", "awal", "utama"}
BANTUAN_WORDS = {"bantuan", "help", "tolong", "bingung", "panduan", "petunjuk"}
SALAM_WORDS = {"halo", "hai", "hi", "hey", "helo", "hola", "assalamualaikum", "assalamu",
               "pagi", "siang", "sore", "malam"}
TERIMAKASIH_WORDS = {"terimakasih", "thanks", "thankyou", "tengkyu"}
IDENTITAS_WORDS = ["siapa kamu", "kamu siapa", "bot apa", "tentang kamu", "kamu robot",
                   "kamu apa", "sipa bot itu apa", "pembuatmu"]

# Kosakata untuk koreksi typo
_VOCAB = set()
for _kws in INTENT_KEYWORDS.values():
    for _kw in _kws:
        for _t in _kw.split():
            if len(_t) >= 4:
                _VOCAB.add(_t)
for _grp in (YA_WORDS, TIDAK_WORDS, BATAL_WORDS, MENU_WORDS, BANTUAN_WORDS,
             SALAM_WORDS, TERIMAKASIH_WORDS):
    for _t in _grp:
        if len(_t) >= 4:
            _VOCAB.add(_t)
_VOCAB |= {"alamat", "nama", "nomor", "ubah", "ganti", "informasi", "daftar", "syarat"}


# =============================================================
#  PEMROSESAN BAHASA
# =============================================================
def normalize(text: str) -> str:
    """Lowercase, bersihkan tanda baca, ganti slang, dan koreksi typo ringan."""
    t = text.lower().strip()
    t = re.sub(r"[^a-z0-9+\s]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    tokens = []
    for tok in t.split():
        tok = NORMALISASI.get(tok, tok)
        if tok not in _VOCAB and tok.isalpha() and len(tok) >= 4:
            match = difflib.get_close_matches(tok, _VOCAB, n=1, cutoff=0.84)
            if match:
                tok = match[0]
        tokens.append(tok)
    return " ".join(tokens)


def _has(norm: str, words) -> bool:
    for w in words:
        if " " in w:
            if w in norm:
                return True
        elif re.search(r"\b" + re.escape(w) + r"\b", norm):
            return True
    return False


def detect_intent(norm: str) -> str:
    """Skoring berbobot: frasa bernilai 2, kata tunggal bernilai 1."""
    scores: dict[str, int] = {}
    for intent, kws in INTENT_KEYWORDS.items():
        score = 0
        for kw in kws:
            if " " in kw:
                if kw in norm:
                    score += 2
            elif re.search(r"\b" + re.escape(kw) + r"\b", norm):
                score += 1
        if score > 0:
            scores[intent] = score
    if not scores:
        return "unknown"
    top = max(scores.values())
    cands = [i for i, v in scores.items() if v == top]
    for i in PRIORITY:
        if i in cands:
            return i
    return cands[0]


def validate_input(field: str, value: str) -> tuple[bool, str]:
    v = value.strip()
    if field == "nik":
        if not REGEX["nik"].match(v):
            return False, "NIK harus tepat **16 digit angka** tanpa spasi. Contoh: `3374012501990001`."
    elif field == "hp":
        if not REGEX["hp"].match(v):
            return False, "Format nomor HP belum tepat. Gunakan `08xxxxxxxxxx` atau `628xxxxxxxxxx`."
    elif field == "nama":
        if any(ch.isdigit() for ch in v):
            return False, "Nama tidak boleh mengandung angka. Mohon masukkan nama sesuai dokumen resmi."
        if not REGEX["nama"].match(v):
            return False, "Nama belum valid. Mohon masukkan minimal 3 huruf, sesuai dokumen resmi."
    elif field == "alamat":
        if len(v) < 6:
            return False, "Alamat terlalu singkat. Mohon cantumkan RT/RW, kelurahan, dan kecamatan."
    return True, ""


# =============================================================
#  BASIS DATA TIKET (simulasi)
# =============================================================
FAKE_TICKET_DB: dict[str, dict] = {}


def generate_ticket(prefix: str) -> str:
    tanggal = datetime.now().strftime("%Y%m%d")
    suffix = "".join(random.choices(string.digits, k=4))
    return f"{prefix}-{tanggal}-{suffix}"


def query_ticket_status(nomor: str) -> dict | None:
    return FAKE_TICKET_DB.get(nomor.upper())


def register_ticket(nomor: str, jenis: str, nama: str):
    FAKE_TICKET_DB[nomor] = {
        "jenis": jenis,
        "nama": nama,
        "status": "Diterima — menunggu verifikasi petugas",
        "tanggal": datetime.now().strftime("%d %B %Y, %H:%M"),
    }


# =============================================================
#  TEMPLAT RESPON
# =============================================================
def resp_sambutan() -> str:
    return (
        "**Selamat datang di SIPA BOT**\n\n"
        "Saya asisten digital pelayanan administrasi kependudukan. Saya dapat membantu Anda:\n\n"
        "**Dokumen Kependudukan**\n"
        "- Informasi & pengajuan **KTP**\n"
        "- Informasi & pengajuan **Kartu Keluarga (KK)**\n"
        "- Informasi & pengajuan **Akta Kelahiran**\n"
        "- Pengajuan **Surat Pindah**\n\n"
        "**Layanan Lain**\n"
        "- Menyampaikan **pengaduan** masyarakat\n"
        "- **Cek status** pengajuan atau laporan\n"
        "- Tanya jawab seputar jam layanan, biaya, lokasi, dan persyaratan\n\n"
        "Silakan sampaikan kebutuhan Anda dengan bahasa sehari-hari, "
        "misalnya _\"saya mau buat KTP\"_ atau _\"jam buka kantor berapa?\"_"
    )


def resp_menu_utama() -> str:
    return (
        "Ada lagi yang bisa saya bantu?\n\n"
        "- **KTP**, **Kartu Keluarga**, **Akta Kelahiran**, atau **Surat Pindah**\n"
        "- **Pengaduan** masalah di lingkungan Anda\n"
        "- **Cek status** dengan nomor tiket\n"
        "- **Pertanyaan umum** (jam, biaya, lokasi, lama proses)\n\n"
        "Cukup ketik kebutuhan Anda."
    )


def resp_layanan() -> str:
    return (
        "Berikut layanan yang dapat saya bantu:\n\n"
        "1. **KTP / e-KTP** — informasi & pengajuan\n"
        "2. **Kartu Keluarga (KK)** — informasi & pengajuan\n"
        "3. **Akta Kelahiran** — informasi & pengajuan\n"
        "4. **Surat Pindah Domisili** — pengajuan\n"
        "5. **Pengaduan Masyarakat** — laporan infrastruktur & pelayanan\n"
        "6. **Cek Status Layanan** — pantau pengajuan dengan nomor tiket\n"
        "7. **Informasi Umum** — jam layanan, biaya, lokasi, durasi proses\n\n"
        "Contoh: ketik _\"syarat akta kelahiran\"_ atau _\"saya ingin lapor jalan rusak\"_."
    )


def resp_identitas() -> str:
    return (
        "**Saya SIPA BOT**, asisten digital untuk pelayanan administrasi kependudukan.\n\n"
        "Saya bekerja dengan pendekatan terstruktur (Finite State Machine) dan pengenalan "
        "maksud berbasis kata kunci, sehingga dapat memandu Anda langkah demi langkah secara "
        "konsisten.\n\nSaya fokus membantu permohonan dokumen kependudukan, pengaduan masyarakat, "
        "dan pengecekan status layanan. Ada yang ingin Anda urus hari ini?"
    )


def resp_info_ktp() -> str:
    return (
        "**Informasi Pembuatan KTP / e-KTP**\n\n"
        "**Persyaratan:**\n"
        "- Surat pengantar dari RT/RW\n"
        "- Fotokopi Kartu Keluarga (KK)\n"
        "- Telah berusia 17 tahun / sudah/pernah menikah\n"
        "- Mengisi formulir F1.01 (bagi penduduk baru)\n\n"
        "**Prosedur:**\n"
        "1. Ambil surat pengantar dari RT/RW\n"
        "2. Datang ke kantor kelurahan/kecamatan\n"
        "3. Serahkan berkas dan lakukan perekaman biometrik\n"
        "4. Tunggu proses pencetakan (1–14 hari kerja)\n\n"
        "**Biaya:** Gratis · **Estimasi:** 1–14 hari kerja\n\n"
        "Ingin saya bantu memulai pengajuannya sekarang? Ketik _\"daftar KTP\"_."
    )


def resp_info_kk() -> str:
    return (
        "**Informasi Pembuatan Kartu Keluarga (KK)**\n\n"
        "**Persyaratan:**\n"
        "- Surat pengantar dari RT/RW\n"
        "- KK lama (untuk perubahan data)\n"
        "- Buku nikah / akta perkawinan\n"
        "- Akta kelahiran anggota keluarga\n"
        "- Surat keterangan pindah (jika dari luar daerah)\n\n"
        "**Prosedur:**\n"
        "1. Siapkan dokumen persyaratan\n"
        "2. Ajukan di kantor kelurahan\n"
        "3. Verifikasi oleh Dinas Dukcapil\n"
        "4. KK terbit dalam 3–7 hari kerja\n\n"
        "**Biaya:** Gratis · **Estimasi:** 3–7 hari kerja\n\n"
        "Mau mengajukan KK sekarang? Ketik _\"daftar KK\"_."
    )


def resp_info_akta() -> str:
    return (
        "**Informasi Pembuatan Akta Kelahiran**\n\n"
        "**Persyaratan:**\n"
        "- Surat keterangan lahir dari rumah sakit/bidan/puskesmas\n"
        "- KTP kedua orang tua\n"
        "- Kartu Keluarga\n"
        "- Buku nikah / akta perkawinan orang tua\n\n"
        "**Prosedur:**\n"
        "1. Siapkan seluruh dokumen\n"
        "2. Ajukan di loket Dinas Dukcapil\n"
        "3. Verifikasi berkas (1–3 hari kerja)\n"
        "4. Akta diterbitkan dan dapat diambil\n\n"
        "**Biaya:** Gratis · **Catatan:** pengurusan anak usia di bawah 60 hari tidak dikenakan denda\n\n"
        "Mau mengajukan akta sekarang? Ketik _\"daftar akta\"_."
    )


def resp_faq_jam() -> str:
    return (
        "**Jam Pelayanan**\n\n"
        "- Senin–Kamis: 08.00–15.00 WIB\n"
        "- Jumat: 08.00–11.00 WIB\n"
        "- Sabtu, Minggu, dan hari libur nasional: tutup\n\n"
        "Disarankan datang sebelum pukul 14.00 agar berkas dapat diproses pada hari yang sama."
    )


def resp_faq_biaya() -> str:
    return (
        "**Biaya Layanan**\n\n"
        "Seluruh layanan administrasi kependudukan (KTP, KK, Akta, Surat Pindah) **tidak dipungut biaya alias gratis**.\n\n"
        "Apabila ada oknum yang meminta pembayaran, mohon laporkan melalui menu pengaduan."
    )


def resp_faq_lokasi() -> str:
    return (
        "**Lokasi Pelayanan**\n\n"
        "- Kantor Kelurahan/Kecamatan sesuai domisili Anda, atau\n"
        "- Dinas Kependudukan dan Pencatatan Sipil (Dukcapil) setempat\n\n"
        "Beberapa layanan juga tersedia melalui sistem daring. Ketik _\"layanan online\"_ untuk detail."
    )


def resp_faq_durasi() -> str:
    return (
        "**Estimasi Waktu Proses**\n\n"
        "- KTP / e-KTP: 1–14 hari kerja\n"
        "- Kartu Keluarga: 3–7 hari kerja\n"
        "- Akta Kelahiran: 1–3 hari kerja\n"
        "- Surat Pindah: 1–3 hari kerja\n\n"
        "Anda dapat memantau perkembangan dengan nomor tiket melalui menu cek status."
    )


def resp_faq_kontak() -> str:
    return (
        "**Narahubung**\n\n"
        "- Call center: (021) 1500-537\n"
        "- WhatsApp: 0811-1500-537\n"
        "- Email: layanan@sipa.go.id\n\n"
        "Jam respons mengikuti jam pelayanan. Untuk laporan, sebaiknya gunakan menu pengaduan agar tercatat dengan nomor tiket."
    )


def resp_faq_online() -> str:
    return (
        "**Layanan Daring**\n\n"
        "Melalui SIPA BOT, Anda dapat melakukan **pendaftaran awal** dan memperoleh **nomor tiket** "
        "tanpa perlu antre di kantor.\n\n"
        "Untuk perekaman biometrik (khusus KTP) dan pengambilan dokumen fisik, kehadiran di kantor "
        "tetap diperlukan sesuai jadwal yang diberikan."
    )


def resp_faq() -> str:
    return (
        "**Pertanyaan yang Sering Diajukan**\n\n"
        "Silakan tanyakan salah satu topik berikut:\n"
        "- _\"jam buka kantor\"_\n"
        "- _\"berapa biaya layanan\"_\n"
        "- _\"lokasi kantor pelayanan\"_\n"
        "- _\"berapa lama proses KTP\"_\n"
        "- _\"nomor kontak / narahubung\"_\n"
        "- _\"apakah bisa online\"_\n\n"
        "Atau langsung sebutkan dokumen yang ingin Anda urus."
    )


def resp_bantuan(state_hint: str = "") -> str:
    base = (
        "**Panduan Singkat**\n\n"
        "Cukup tulis kebutuhan Anda secara alami, contoh:\n"
        "- _\"mau buat KTP\"_ — informasi & pengajuan KTP\n"
        "- _\"daftar kartu keluarga\"_ — pengajuan KK\n"
        "- _\"lapor lampu jalan mati\"_ — pengaduan\n"
        "- _\"cek tiket KTP-20250601-1234\"_ — pantau status\n"
        "- _\"jam buka\"_ atau _\"biaya\"_ — informasi umum\n\n"
        "Kapan saja Anda bisa mengetik **menu** untuk kembali, atau **batal** untuk membatalkan proses berjalan."
    )
    if state_hint:
        return state_hint + "\n\n" + base
    return base


def resp_terima_kasih() -> str:
    return random.choice([
        "Sama-sama. Senang dapat membantu. Ada lagi yang ingin Anda urus?",
        "Dengan senang hati. Jika ada keperluan administrasi lain, silakan sampaikan.",
        "Terima kasih telah menggunakan SIPA BOT. Saya siap membantu kapan saja.",
    ])


def resp_salam_lanjutan() -> str:
    return "Halo, senang Anda kembali. " + resp_menu_utama()


def resp_tidak_mengerti() -> str:
    return (
        "Mohon maaf, saya belum memahami maksud Anda.\n\n"
        "Saya khusus membantu urusan **administrasi kependudukan** — KTP, Kartu Keluarga, "
        "Akta Kelahiran, Surat Pindah — serta **pengaduan** dan **cek status**.\n\n"
        "Ketik **menu** untuk melihat layanan, atau sebutkan dokumen yang ingin Anda urus. "
        "Bila ragu, ketik **bantuan**."
    )


# =============================================================
#  MESIN UTAMA
# =============================================================
DATA_ENTRY_STATES = {
    State.KTP_NAMA, State.KTP_NIK, State.KTP_ALAMAT, State.KTP_HP,
    State.KK_NAMA, State.KK_NIK, State.KK_ALAMAT, State.KK_HP,
    State.AKTA_NAMA, State.AKTA_NIK, State.AKTA_ALAMAT, State.AKTA_HP,
    State.PINDAH_NAMA, State.PINDAH_NIK, State.PINDAH_ALAMAT_ASAL,
    State.PINDAH_ALAMAT_TUJUAN, State.PINDAH_HP,
    State.PENGADUAN, State.PENGADUAN_DETAIL, State.PENGADUAN_HP,
    State.CEK_STATUS,
}
CONFIRM_STATES = {
    State.KTP_KONFIRMASI, State.KK_KONFIRMASI,
    State.AKTA_KONFIRMASI, State.PINDAH_KONFIRMASI,
}

# Peta state pengisian -> (flow, field) untuk fitur "ubah <field>"
FIELD_OF_STATE = {
    State.KTP_NAMA: "nama", State.KTP_NIK: "nik", State.KTP_ALAMAT: "alamat", State.KTP_HP: "hp",
    State.KK_NAMA: "nama", State.KK_NIK: "nik", State.KK_ALAMAT: "alamat", State.KK_HP: "hp",
    State.AKTA_NAMA: "nama", State.AKTA_NIK: "nik", State.AKTA_ALAMAT: "alamat", State.AKTA_HP: "hp",
    State.PINDAH_NAMA: "nama", State.PINDAH_NIK: "nik",
    State.PINDAH_ALAMAT_ASAL: "alamat_asal", State.PINDAH_ALAMAT_TUJUAN: "alamat_tujuan",
    State.PINDAH_HP: "hp",
}

STEP_HINT = {
    State.KTP_NAMA: "Anda sedang mengisi **nama** untuk pengajuan KTP.",
    State.KTP_NIK: "Anda sedang mengisi **NIK** untuk pengajuan KTP.",
    State.KTP_ALAMAT: "Anda sedang mengisi **alamat** untuk pengajuan KTP.",
    State.KTP_HP: "Anda sedang mengisi **nomor HP** untuk pengajuan KTP.",
    State.PENGADUAN: "Anda sedang menuliskan **isi pengaduan**.",
    State.CEK_STATUS: "Anda sedang diminta memasukkan **nomor tiket**.",
}


class SIPABotEngine:
    def __init__(self):
        self.fsm = FSMachine()
        self.context: dict = {}
        self.pengaduan_type: str = ""
        self.editing: State | None = None

    # ---------- util ----------
    def _reset_context(self):
        self.context = {}
        self.pengaduan_type = ""
        self.editing = None

    def _maybe_return_to_confirm(self):
        """Jika sedang mengedit satu field, kembali langsung ke ringkasan konfirmasi."""
        if self.editing:
            cs = self.editing
            self.editing = None
            self.fsm.force_state(cs)
            return "Perubahan tersimpan.\n\n" + self._summary_for(cs)
        return None

    def _summary_for(self, confirm_state: State) -> str:
        if confirm_state == State.PINDAH_KONFIRMASI:
            return self._ringkasan_pindah()
        jenis = {
            State.KTP_KONFIRMASI: "KTP",
            State.KK_KONFIRMASI: "KK",
            State.AKTA_KONFIRMASI: "Akta Kelahiran",
        }[confirm_state]
        return self._ringkasan_konfirmasi(jenis)

    def _infer_pengaduan_type(self, text: str) -> str:
        t = text.lower()
        if any(k in t for k in ["jalan", "aspal", "lubang", "jembatan"]):
            return "Jalan Rusak"
        if any(k in t for k in ["lampu", "penerangan", "gelap"]):
            return "Lampu Jalan Mati"
        if any(k in t for k in ["sampah", "tumpukan", "bau"]):
            return "Sampah Menumpuk"
        if any(k in t for k in ["drainase", "selokan", "tersumbat", "banjir", "got"]):
            return "Drainase Tersumbat"
        if any(k in t for k in ["pelayanan", "petugas", "lambat", "tidak ramah", "antre"]):
            return "Pelayanan Publik"
        return "Pengaduan Umum"

    # ---------- entry point ----------
    def process(self, user_input: str) -> str:
        raw = user_input.strip()
        if not raw:
            return "Silakan ketik pesan Anda terlebih dahulu."

        norm = normalize(raw)
        state = self.fsm.current_state

        # IDLE -> sambutan
        if state == State.IDLE:
            self.fsm.force_state(State.MENU_UTAMA)
            return resp_sambutan()

        # ---- perintah global yang berlaku kapan saja ----
        in_flow = state in DATA_ENTRY_STATES or state in CONFIRM_STATES

        if _has(norm, BATAL_WORDS) and in_flow:
            self._reset_context()
            self.fsm.force_state(State.MENU_UTAMA)
            return "Baik, proses dibatalkan. " + resp_menu_utama()

        if _has(norm, MENU_WORDS) and not _has(norm, INTENT_KEYWORDS["ajukan_pindah"]):
            self._reset_context()
            self.fsm.force_state(State.MENU_UTAMA)
            return resp_menu_utama()

        if _has(norm, BANTUAN_WORDS):
            return resp_bantuan(STEP_HINT.get(state, ""))

        if _has(norm, IDENTITAS_WORDS):
            return resp_identitas()

        # ---- penanganan sesuai state ----
        if state in CONFIRM_STATES:
            return self._handle_confirmation(state, norm)

        if state in DATA_ENTRY_STATES:
            return self._handle_data_entry(state, raw, norm)

        # terima kasih / salam hanya di luar pengisian
        if _has(norm, TERIMAKASIH_WORDS):
            return resp_terima_kasih()
        if _has(norm, SALAM_WORDS) and state == State.MENU_UTAMA:
            return resp_salam_lanjutan()

        # ---- routing intent (state menu / info / faq) ----
        return self._route_intent(norm)

    # ---------- routing ----------
    def _route_intent(self, norm: str) -> str:
        intent = detect_intent(norm)

        if intent == "ajukan_ktp":
            self._reset_context()
            self.fsm.force_state(State.KTP_NAMA)
            return ("**Pengajuan KTP**\n\nBaik, mari kita mulai. "
                    "Mohon masukkan **nama lengkap** sesuai akta kelahiran.\n\n"
                    "_(Ketik **batal** kapan saja untuk membatalkan.)_")
        if intent == "ajukan_kk":
            self._reset_context()
            self.fsm.force_state(State.KK_NAMA)
            return ("**Pengajuan Kartu Keluarga**\n\nSilakan masukkan **nama kepala keluarga**.\n\n"
                    "_(Ketik **batal** untuk membatalkan.)_")
        if intent == "ajukan_akta":
            self._reset_context()
            self.fsm.force_state(State.AKTA_NAMA)
            return ("**Pengajuan Akta Kelahiran**\n\nSilakan masukkan **nama anak** "
                    "(sesuai yang akan tertera di akta).\n\n_(Ketik **batal** untuk membatalkan.)_")
        if intent == "ajukan_pindah":
            self._reset_context()
            self.fsm.force_state(State.PINDAH_NAMA)
            return ("**Pengajuan Surat Pindah**\n\nSilakan masukkan **nama lengkap** pemohon.\n\n"
                    "_(Ketik **batal** untuk membatalkan.)_")
        if intent == "pengaduan":
            self._reset_context()
            self.fsm.force_state(State.PENGADUAN)
            return (
                "**Layanan Pengaduan Masyarakat**\n\n"
                "Saya siap mencatat laporan Anda. Contoh hal yang dapat dilaporkan: "
                "jalan rusak, lampu jalan mati, sampah menumpuk, drainase tersumbat, "
                "atau pelayanan publik.\n\n"
                "Silakan ceritakan masalah yang ingin dilaporkan."
            )
        if intent == "cek_status":
            self.fsm.force_state(State.CEK_STATUS)
            return ("**Cek Status Pengajuan / Pengaduan**\n\n"
                    "Silakan masukkan **nomor tiket** Anda.\n"
                    "_Contoh: `KTP-20250601-1234`._")
        if intent == "info_ktp":
            self.fsm.force_state(State.INFO_KTP)
            return resp_info_ktp()
        if intent == "info_kk":
            self.fsm.force_state(State.INFO_KK)
            return resp_info_kk()
        if intent == "info_akta":
            self.fsm.force_state(State.INFO_AKTA)
            return resp_info_akta()
        if intent == "faq_jam":
            return resp_faq_jam()
        if intent == "faq_biaya":
            return resp_faq_biaya()
        if intent == "faq_lokasi":
            return resp_faq_lokasi()
        if intent == "faq_durasi":
            return resp_faq_durasi()
        if intent == "faq_kontak":
            return resp_faq_kontak()
        if intent == "faq_online":
            return resp_faq_online()
        if intent == "faq":
            self.fsm.force_state(State.FAQ)
            return resp_faq()
        if intent == "layanan":
            return resp_layanan()

        return resp_tidak_mengerti()

    # ---------- pengisian data ----------
    def _handle_data_entry(self, state: State, raw: str, norm: str) -> str:
        # ---- KTP ----
        if state == State.KTP_NAMA:
            return self._capture_name(raw, State.KTP_NIK, "KTP",
                                      "Sekarang masukkan **NIK** (16 digit angka).")
        if state == State.KTP_NIK:
            return self._capture_field("nik", raw, State.KTP_ALAMAT,
                                       "NIK tercatat. Masukkan **alamat lengkap** (RT/RW, kelurahan, kecamatan).")
        if state == State.KTP_ALAMAT:
            return self._capture_field("alamat", raw, State.KTP_HP,
                                       "Alamat tercatat. Masukkan **nomor HP aktif** (contoh: `081234567890`).")
        if state == State.KTP_HP:
            return self._capture_hp_then_confirm(raw, State.KTP_KONFIRMASI, "KTP")

        # ---- KK ----
        if state == State.KK_NAMA:
            return self._capture_name(raw, State.KK_NIK, "KK",
                                      "Masukkan **NIK kepala keluarga** (16 digit).")
        if state == State.KK_NIK:
            return self._capture_field("nik", raw, State.KK_ALAMAT,
                                       "NIK tercatat. Masukkan **alamat lengkap** keluarga.")
        if state == State.KK_ALAMAT:
            return self._capture_field("alamat", raw, State.KK_HP,
                                       "Alamat tercatat. Masukkan **nomor HP** yang dapat dihubungi.")
        if state == State.KK_HP:
            return self._capture_hp_then_confirm(raw, State.KK_KONFIRMASI, "KK")

        # ---- AKTA ----
        if state == State.AKTA_NAMA:
            return self._capture_name(raw, State.AKTA_NIK, "Akta Kelahiran",
                                      "Masukkan **NIK ayah** (16 digit).")
        if state == State.AKTA_NIK:
            return self._capture_field("nik", raw, State.AKTA_ALAMAT,
                                       "NIK tercatat. Masukkan **alamat lengkap** orang tua.")
        if state == State.AKTA_ALAMAT:
            return self._capture_field("alamat", raw, State.AKTA_HP,
                                       "Alamat tercatat. Masukkan **nomor HP** orang tua.")
        if state == State.AKTA_HP:
            return self._capture_hp_then_confirm(raw, State.AKTA_KONFIRMASI, "Akta Kelahiran")

        # ---- PINDAH ----
        if state == State.PINDAH_NAMA:
            return self._capture_name(raw, State.PINDAH_NIK, "Surat Pindah",
                                      "Masukkan **NIK** pemohon (16 digit).")
        if state == State.PINDAH_NIK:
            return self._capture_field("nik", raw, State.PINDAH_ALAMAT_ASAL,
                                       "NIK tercatat. Masukkan **alamat asal** (domisili saat ini).")
        if state == State.PINDAH_ALAMAT_ASAL:
            return self._capture_field("alamat_asal", raw, State.PINDAH_ALAMAT_TUJUAN,
                                       "Alamat asal tercatat. Masukkan **alamat tujuan** (domisili baru).",
                                       validate_as="alamat")
        if state == State.PINDAH_ALAMAT_TUJUAN:
            return self._capture_field("alamat_tujuan", raw, State.PINDAH_HP,
                                       "Alamat tujuan tercatat. Masukkan **nomor HP** yang dapat dihubungi.",
                                       validate_as="alamat")
        if state == State.PINDAH_HP:
            return self._capture_hp_then_confirm(raw, State.PINDAH_KONFIRMASI, "Surat Pindah")

        # ---- PENGADUAN ----
        if state == State.PENGADUAN:
            self.pengaduan_type = self._infer_pengaduan_type(raw)
            self.context["jenis"] = self.pengaduan_type
            self.context["deskripsi"] = raw
            self.fsm.force_state(State.PENGADUAN_DETAIL)
            return (
                f"Jenis pengaduan terdeteksi: **{self.pengaduan_type}**.\n\n"
                "Mohon lengkapi informasi berikut dalam satu pesan:\n"
                "- Lokasi kejadian (nama jalan/kelurahan/kecamatan)\n"
                "- Waktu kejadian\n"
                "- Kondisi saat ini"
            )
        if state == State.PENGADUAN_DETAIL:
            if len(raw) < 6:
                return "Mohon berikan detail yang lebih lengkap (lokasi, waktu, dan kondisi)."
            self.context["detail"] = raw
            self.fsm.force_state(State.PENGADUAN_HP)
            return "Detail tercatat. Masukkan **nomor HP** Anda agar petugas dapat menindaklanjuti."
        if state == State.PENGADUAN_HP:
            valid, pesan = validate_input("hp", raw)
            if not valid:
                return pesan + "\n\nSilakan masukkan nomor HP yang benar, atau ketik **batal**."
            self.context["hp"] = raw.strip()
            tiket = generate_ticket("LPR")
            register_ticket(tiket, self.context.get("jenis", "Pengaduan"), "Pelapor")
            self.fsm.force_state(State.MENU_UTAMA)
            return (
                "**Laporan berhasil dikirim**\n\n"
                f"- Jenis: **{self.context.get('jenis', '-')}**\n"
                f"- Nomor laporan: `{tiket}`\n\n"
                "Laporan Anda akan ditindaklanjuti petugas dalam 1×24 jam kerja. "
                "Simpan nomor laporan untuk pengecekan status.\n\n" + resp_menu_utama()
            )

        # ---- CEK STATUS ----
        if state == State.CEK_STATUS:
            return self._handle_cek_status(raw)

        return resp_tidak_mengerti()

    # ---------- helper pengisian ----------
    def _capture_name(self, raw: str, next_state: State, jenis: str, next_prompt: str) -> str:
        valid, pesan = validate_input("nama", raw)
        if not valid:
            return pesan + "\n\nSilakan masukkan nama yang benar, atau ketik **batal**."
        self.context["nama"] = raw.strip().title()
        edited = self._maybe_return_to_confirm()
        if edited:
            return edited
        self.fsm.force_state(next_state)
        return f"Nama tercatat: **{self.context['nama']}**.\n\n{next_prompt}"

    def _capture_field(self, field: str, raw: str, next_state: State, next_prompt: str,
                       validate_as: str | None = None) -> str:
        check = validate_as or field
        valid, pesan = validate_input(check, raw)
        if not valid:
            return pesan + "\n\nSilakan coba lagi, atau ketik **batal**."
        self.context[field] = raw.strip()
        edited = self._maybe_return_to_confirm()
        if edited:
            return edited
        self.fsm.force_state(next_state)
        return next_prompt

    def _capture_hp_then_confirm(self, raw: str, confirm_state: State, jenis: str) -> str:
        valid, pesan = validate_input("hp", raw)
        if not valid:
            return pesan + "\n\nSilakan masukkan nomor HP yang benar, atau ketik **batal**."
        self.context["hp"] = raw.strip()
        self.editing = None
        self.fsm.force_state(confirm_state)
        if jenis == "Surat Pindah":
            return self._ringkasan_pindah()
        return self._ringkasan_konfirmasi(jenis)

    # ---------- konfirmasi & edit ----------
    def _handle_confirmation(self, state: State, norm: str) -> str:
        jenis_map = {
            State.KTP_KONFIRMASI: ("KTP", "KTP"),
            State.KK_KONFIRMASI: ("KK", "KK"),
            State.AKTA_KONFIRMASI: ("Akta Kelahiran", "AKTA"),
            State.PINDAH_KONFIRMASI: ("Surat Pindah", "PINDAH"),
        }
        jenis, prefix = jenis_map[state]

        # opsi mengubah field tertentu
        if _has(norm, {"ubah", "ganti", "koreksi", "edit"}):
            target = self._field_target(norm, jenis)
            if target:
                back_state, label = target
                self.editing = state
                self.fsm.force_state(back_state)
                return f"Baik, silakan masukkan ulang **{label}**."
            return ("Bagian mana yang ingin diubah? Contoh: _\"ubah nama\"_, _\"ubah NIK\"_, "
                    "_\"ubah alamat\"_, atau _\"ubah HP\"_.")

        if _has(norm, YA_WORDS) and not _has(norm, TIDAK_WORDS):
            tiket = generate_ticket(prefix)
            register_ticket(tiket, jenis, self.context.get("nama", "-"))
            self.fsm.force_state(State.MENU_UTAMA)
            return self._resp_selesai(jenis, tiket)

        if _has(norm, TIDAK_WORDS) or _has(norm, BATAL_WORDS):
            self._reset_context()
            self.fsm.force_state(State.MENU_UTAMA)
            return "Pengajuan dibatalkan. " + resp_menu_utama()

        return ("Mohon konfirmasi data Anda. Ketik **ya** untuk mengirim, **tidak** untuk membatalkan, "
                "atau _\"ubah <bagian>\"_ untuk mengoreksi (mis. _\"ubah alamat\"_).")

    def _field_target(self, norm: str, jenis: str):
        if "nama" in norm:
            return (self._state_for(jenis, "nama"), "nama")
        if "nik" in norm:
            return (self._state_for(jenis, "nik"), "NIK")
        if "hp" in norm or "telepon" in norm or "nomor" in norm:
            return (self._state_for(jenis, "hp"), "nomor HP")
        if "tujuan" in norm:
            return (State.PINDAH_ALAMAT_TUJUAN, "alamat tujuan")
        if "asal" in norm:
            return (State.PINDAH_ALAMAT_ASAL, "alamat asal")
        if "alamat" in norm:
            if jenis == "Surat Pindah":
                return (State.PINDAH_ALAMAT_ASAL, "alamat asal")
            return (self._state_for(jenis, "alamat"), "alamat")
        return None

    def _state_for(self, jenis: str, field: str) -> State:
        table = {
            "KTP": {"nama": State.KTP_NAMA, "nik": State.KTP_NIK,
                    "alamat": State.KTP_ALAMAT, "hp": State.KTP_HP},
            "KK": {"nama": State.KK_NAMA, "nik": State.KK_NIK,
                   "alamat": State.KK_ALAMAT, "hp": State.KK_HP},
            "Akta Kelahiran": {"nama": State.AKTA_NAMA, "nik": State.AKTA_NIK,
                               "alamat": State.AKTA_ALAMAT, "hp": State.AKTA_HP},
            "Surat Pindah": {"nama": State.PINDAH_NAMA, "nik": State.PINDAH_NIK,
                             "hp": State.PINDAH_HP},
        }
        return table[jenis][field]

    # ---------- cek status ----------
    def _handle_cek_status(self, raw: str) -> str:
        tiket_found = None
        for w in raw.upper().split():
            if REGEX["tiket"].match(w):
                tiket_found = w
                break
        if not tiket_found and REGEX["tiket"].match(raw.upper().strip()):
            tiket_found = raw.upper().strip()

        if not tiket_found:
            return (
                "Nomor tiket belum dikenali. Format yang benar:\n"
                "`KTP-YYYYMMDD-XXXX`, `KK-YYYYMMDD-XXXX`, `AKTA-YYYYMMDD-XXXX`, "
                "`PINDAH-YYYYMMDD-XXXX`, atau `LPR-YYYYMMDD-XXXX`.\n\n"
                "Silakan masukkan kembali, atau ketik **batal**."
            )

        data = query_ticket_status(tiket_found)
        self.fsm.force_state(State.MENU_UTAMA)
        if data:
            return (
                f"**Status Tiket `{tiket_found}`**\n\n"
                f"- Layanan: {data['jenis']}\n"
                f"- Atas nama: {data['nama']}\n"
                f"- Tanggal pengajuan: {data['tanggal']}\n"
                f"- Status: **{data['status']}**\n\n" + resp_menu_utama()
            )
        return (
            f"Nomor tiket **`{tiket_found}`** tidak ditemukan.\n\n"
            "Kemungkinan penyebab:\n"
            "- Tiket dibuat di sesi yang berbeda (data simulasi tersimpan per sesi)\n"
            "- Terdapat salah ketik pada nomor tiket\n\n"
            "Silakan periksa kembali atau hubungi kantor pelayanan setempat.\n\n" + resp_menu_utama()
        )

    # ---------- ringkasan & penutup ----------
    def _ringkasan_konfirmasi(self, jenis: str) -> str:
        return (
            f"**Ringkasan Pengajuan {jenis}**\n\n"
            f"- Nama: **{self.context.get('nama', '-')}**\n"
            f"- NIK: **{self.context.get('nik', '-')}**\n"
            f"- Alamat: **{self.context.get('alamat', '-')}**\n"
            f"- Nomor HP: **{self.context.get('hp', '-')}**\n\n"
            "Apakah data di atas sudah benar?\n"
            "Ketik **ya** untuk mengirim, **tidak** untuk membatalkan, "
            "atau _\"ubah <bagian>\"_ untuk mengoreksi."
        )

    def _ringkasan_pindah(self) -> str:
        return (
            "**Ringkasan Pengajuan Surat Pindah**\n\n"
            f"- Nama: **{self.context.get('nama', '-')}**\n"
            f"- NIK: **{self.context.get('nik', '-')}**\n"
            f"- Alamat asal: **{self.context.get('alamat_asal', '-')}**\n"
            f"- Alamat tujuan: **{self.context.get('alamat_tujuan', '-')}**\n"
            f"- Nomor HP: **{self.context.get('hp', '-')}**\n\n"
            "Apakah data di atas sudah benar?\n"
            "Ketik **ya** untuk mengirim, **tidak** untuk membatalkan, "
            "atau _\"ubah <bagian>\"_ untuk mengoreksi."
        )

    def _resp_selesai(self, jenis: str, tiket: str) -> str:
        return (
            f"**Pengajuan {jenis} berhasil dikirim**\n\n"
            f"- Nomor tiket Anda: `{tiket}`\n\n"
            "**Langkah selanjutnya:**\n"
            "1. Simpan nomor tiket untuk pengecekan status\n"
            "2. Siapkan dokumen fisik persyaratan\n"
            "3. Datang ke kantor pelayanan sesuai jadwal\n"
            "4. Proses akan diselesaikan dalam waktu kerja yang berlaku\n\n"
            f"Anda dapat memantau status kapan saja dengan mengetik _\"cek tiket {tiket}\"_.\n\n"
            "Terima kasih telah menggunakan SIPA BOT.\n\n" + resp_menu_utama()
        )
