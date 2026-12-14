import os
from datetime import date
from flask import Blueprint, flash, redirect, render_template, request, url_for
from models.pembayaran import PembayaranIuran
from models.penghuni import Penghuni
from models.repository import RepositoryIuran, TagihanRepository
from models.tagihan import TagihanBulanan, TagihanTambahan

iuran_bp = Blueprint("iuran", __name__)


def buat_repo() -> RepositoryIuran:
    host = os.getenv("DB_HOST") or os.getenv("MYSQLHOST") or "localhost"
    user = os.getenv("DB_USER") or os.getenv("MYSQLUSER") or "root"
    password = os.getenv("DB_PASSWORD")
    if password is None:
        password = os.getenv("MYSQLPASSWORD") or ""
    database = os.getenv("DB_NAME") or os.getenv("MYSQLDATABASE") or "db_kos_iuran"
    port_raw = os.getenv("DB_PORT") or os.getenv("MYSQLPORT") or "3306"
    try:
        port = int(port_raw)
    except ValueError:
        port = 3306

    return TagihanRepository(
        host=host,
        user=user,
        password=password,
        database=database,
        port=port,
    )

def buat_id_otomatis(awalan: str, daftar_id: list[str]) -> str:
    angka_terbesar = 0
    for item_id in daftar_id:
        if item_id.upper().startswith(awalan.upper()):
            sisa = item_id[len(awalan):]
            if sisa.isdigit():
                angka_terbesar = max(angka_terbesar, int(sisa))
    return f"{awalan}{angka_terbesar + 1:02d}"


@iuran_bp.route("/", methods=["GET", "POST"])
def index():
    repo: RepositoryIuran = buat_repo()
    hari_ini = date.today().isoformat()
    penghuni_list = []
    data_tagihan = []
    riwayat_list = []

    try:
        if request.method == "POST":
            aksi = request.form.get("aksi")

            if aksi == "tambah_penghuni":
                penghuni = Penghuni(
                    request.form["id_penghuni"].strip(),
                    request.form["nama"].strip(),
                    request.form["unit"].strip(),
                    True,
                )
                repo.simpan_penghuni(penghuni)
                flash("Data penghuni berhasil disimpan.", "sukses")

            elif aksi == "tambah_tagihan":
                id_penghuni = request.form["id_penghuni"].strip()
                penghuni_terpilih = next(
                    (p for p in repo.semua_penghuni() if p.id_penghuni == id_penghuni),
                    None,
                )
                if not penghuni_terpilih:
                    raise ValueError("Penghuni tidak ditemukan.")

                jenis = request.form["jenis_tagihan"]
                id_tagihan = request.form["id_tagihan"].strip()
                periode = request.form["periode"].strip()
                nominal_dasar = float(request.form["nominal_dasar"])

                if jenis == "bulanan":
                    jatuh_tempo = request.form["jatuh_tempo"].strip()
                    tagihan = TagihanBulanan(
                        id_tagihan=id_tagihan,
                        penghuni=penghuni_terpilih,
                        periode=periode,
                        nominal_dasar=nominal_dasar,
                        jatuh_tempo=jatuh_tempo,
                    )
                else:
                    keterangan = request.form["keterangan"].strip() or "Tagihan Tambahan"
                    tagihan = TagihanTambahan(
                        id_tagihan=id_tagihan,
                        penghuni=penghuni_terpilih,
                        periode=periode,
                        nominal_dasar=nominal_dasar,
                        keterangan=keterangan,
                    )

                repo.simpan_tagihan(tagihan)
                flash("Tagihan berhasil ditambahkan.", "sukses")

            return redirect(url_for("iuran.index"))

        penghuni_list = repo.semua_penghuni()
        tagihan_list = repo.semua_tagihan()
        riwayat_list = repo.riwayat_pembayaran()

        data_tagihan = [
            {
                "obj": t,
                "estimasi_total": t.hitung_total_bayar(hari_ini),
            }
            for t in tagihan_list
        ]

    except Exception as e:
        flash(f"Terjadi kesalahan: {e}", "error")
    finally:
        repo.tutup_koneksi()

    id_penghuni_otomatis = buat_id_otomatis("P", [p.id_penghuni for p in penghuni_list])
    id_tagihan_otomatis = buat_id_otomatis("T", [d["obj"].id_tagihan for d in data_tagihan])
    id_bayar_otomatis = buat_id_otomatis(
        "BYR", [r["id_pembayaran"] for r in riwayat_list]
    )

    return render_template(
        "index.html",
        penghuni_list=penghuni_list,
        data_tagihan=data_tagihan,
        riwayat_list=riwayat_list,
        hari_ini=hari_ini,
        id_penghuni_otomatis=id_penghuni_otomatis,
        id_tagihan_otomatis=id_tagihan_otomatis,
        id_bayar_otomatis=id_bayar_otomatis,
    )


@iuran_bp.route("/bayar", methods=["POST"])
def bayar():
    repo: RepositoryIuran = buat_repo()
    try:
        id_pembayaran = request.form["id_pembayaran"].strip()
        id_tagihan = request.form["id_tagihan"].strip()
        tanggal_bayar = request.form["tanggal_bayar"].strip()
        nominal = float(request.form["nominal"])

        tagihan = repo.cari_tagihan(id_tagihan)
        total_bayar = tagihan.proses_bayar(nominal, tanggal_bayar)

        pembayaran = PembayaranIuran(
            id_pembayaran=id_pembayaran,
            id_tagihan=id_tagihan,
            tanggal_bayar=tanggal_bayar,
            jumlah_bayar=total_bayar,
        )
        repo.simpan_pembayaran(pembayaran)
        repo.simpan_tagihan(tagihan)
        flash(f"Pembayaran tagihan {id_tagihan} berhasil dicatat.", "sukses")
    except Exception as e:
        flash(f"Gagal memproses pembayaran: {e}", "error")
    finally:
        repo.tutup_koneksi()

    return redirect(url_for("iuran.index"))
