from models.penghuni import Penghuni
from models.tagihan import TagihanBulanan, TagihanTambahan
from models.pembayaran import PembayaranIuran
from models.repository import TagihanRepository

repo = TagihanRepository()

# 1. Data 3 penghuni
p1 = Penghuni("P01", "Nayla", "Kamar A1")
p2 = Penghuni("P02", "Saskia", "Kamar A2")
p3 = Penghuni("P03", "Vickya", "Kamar A3")

for p in (p1, p2, p3):
    repo.simpan_penghuni(p)

# 2. Data tagihan masing-masing penghuni
t1 = TagihanBulanan("T01", p1, "2026-12", 800000, "2026-12-05")
t2 = TagihanBulanan("T02", p2, "2026-12", 800000, "2026-12-15")
t3 = TagihanTambahan("T03", p3, "2026-12", 150000, "Iuran Kebersihan & WiFi")

for t in (t1, t2, t3):
    repo.simpan_tagihan(t)

# 3. Simulasi pembayaran tagihan T01 (Nayla) yang telat -> kena denda 5%
tagihan_nayla = repo.cari_tagihan("T01")
if not tagihan_nayla.status_lunas:
    total_bayar = tagihan_nayla.proses_bayar(840000, "2026-12-09")
    repo.simpan_tagihan(tagihan_nayla)
    repo.simpan_pembayaran(PembayaranIuran("BYR01", tagihan_nayla.id_tagihan, "2026-12-09", total_bayar))

# 4. Tampilkan semua tagihan dari database MySQL
for t in repo.semua_tagihan():
    status = "Lunas" if t.status_lunas else "Belum Lunas"
    print(f"[{t.id_tagihan}] {t.penghuni.nama} ({t.penghuni.unit}) | Denda: Rp{t.denda:,.0f} | Status: {status}")