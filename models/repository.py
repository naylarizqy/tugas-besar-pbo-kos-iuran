from abc import ABC, abstractmethod
import mysql.connector
from models.penghuni import Penghuni
from models.tagihan import Tagihan, TagihanBulanan, TagihanTambahan
from models.pembayaran import PembayaranIuran


class RepositoryIuran(ABC):
    @abstractmethod
    def _connect(self):
        if getattr(self, "_TagihanRepository__conn", None) is None or not self.__conn.is_connected():
            self.__conn = mysql.connector.connect(
                host=self._host,
                user=self._user,
                password=self._password,
                database=self._database,
                port=self._port,
            )
        return self.__conn

    def tutup_koneksi(self) -> None:
        pass

    @abstractmethod
    def simpan_penghuni(self, penghuni) -> None:
        pass

    @abstractmethod
    def semua_penghuni(self) -> list:
        pass

    @abstractmethod
    def simpan_tagihan(self, tagihan) -> None:
        pass

    @abstractmethod
    def cari_tagihan(self, id_tagihan: str):
        pass

    @abstractmethod
    def semua_tagihan(self) -> list:
        pass

    @abstractmethod
    def simpan_pembayaran(self, pembayaran) -> None:
        pass

    @abstractmethod
    def riwayat_pembayaran(self) -> list[dict]:
        pass

    @abstractmethod
    def hapus_tagihan(self, id_tagihan: str) -> bool:
        raise NotImplementedError


class TagihanRepository(RepositoryIuran):
    def __init__(self, host="localhost", user="root", password="", database="db_kos_iuran", port: int = 3306):
        self._host = host
        self._user = user
        self._password = password
        self._database = database
        self._port = port
        self.__conn = mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=database,
                port=port,
        )

    def tutup_koneksi(self) -> None:
        if self.__conn and self.__conn.is_connected():
            self.__conn.close()

    def simpan_penghuni(self, penghuni: Penghuni) -> None:
        cursor = self.__conn.cursor()
        sql = """
            INSERT INTO penghuni (id_penghuni, nama, unit, aktif)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE nama = VALUES(nama), unit = VALUES(unit), aktif = VALUES(aktif)
        """
        cursor.execute(sql, (penghuni.id_penghuni, penghuni.nama, penghuni.unit, penghuni.aktif))
        self.__conn.commit()
        cursor.close()

    def semua_penghuni(self) -> list[Penghuni]:
        cursor = self.__conn.cursor(dictionary=True)
        sql = "SELECT id_penghuni, nama, unit, aktif FROM penghuni ORDER BY id_penghuni"
        cursor.execute(sql)
        rows = cursor.fetchall()
        cursor.close()
        return [Penghuni(r["id_penghuni"], r["nama"], r["unit"], bool(r["aktif"])) for r in rows]

    def simpan_tagihan(self, tagihan: Tagihan) -> None:
        cursor = self.__conn.cursor()
        if isinstance(tagihan, TagihanBulanan):
            jenis = "bulanan"
            jatuh_tempo = tagihan.jatuh_tempo
            keterangan = None
        else:
            jenis = "tambahan"
            jatuh_tempo = None
            keterangan = tagihan.keterangan

        sql = """
            INSERT INTO tagihan (
                id_tagihan, id_penghuni, jenis_tagihan, periode,
                nominal_dasar, denda, lunas, jatuh_tempo, keterangan
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                nominal_dasar = VALUES(nominal_dasar),
                denda = VALUES(denda),
                lunas = VALUES(lunas),
                jatuh_tempo = VALUES(jatuh_tempo),
                keterangan = VALUES(keterangan)
        """
        cursor.execute(
            sql,
            (
                tagihan.id_tagihan,
                tagihan.penghuni.id_penghuni,
                jenis,
                tagihan.periode,
                tagihan.nominal_dasar,
                tagihan.denda,
                tagihan.status_lunas,
                jatuh_tempo,
                keterangan,
            ),
        )
        self.__conn.commit()
        cursor.close()

    def _baris_ke_tagihan(self, row: dict) -> Tagihan:
        penghuni = Penghuni(
            row["id_penghuni"],
            row["nama"],
            row["unit"],
            bool(row["aktif"]),
        )
        if row["jenis_tagihan"] == "bulanan":
            return TagihanBulanan(
                row["id_tagihan"],
                penghuni,
                row["periode"],
                row["nominal_dasar"],
                row["jatuh_tempo"],
                row["denda"],
                bool(row["lunas"]),
            )
        return TagihanTambahan(
            row["id_tagihan"],
            penghuni,
            row["periode"],
            row["nominal_dasar"],
            row["keterangan"],
            row["denda"],
            bool(row["lunas"]),
        )

    def cari_tagihan(self, id_tagihan: str) -> Tagihan:
        cursor = self.__conn.cursor(dictionary=True)
        sql = """
            SELECT t.*, p.nama, p.unit, p.aktif
            FROM tagihan t
            JOIN penghuni p ON t.id_penghuni = p.id_penghuni
            WHERE t.id_tagihan = %s
        """
        cursor.execute(sql, (id_tagihan,))
        row = cursor.fetchone()
        cursor.close()

        if not row:
            raise ValueError(f"Tagihan dengan ID '{id_tagihan}' tidak ditemukan.")
        return self._baris_ke_tagihan(row)

    def semua_tagihan(self) -> list[Tagihan]:
        cursor = self.__conn.cursor(dictionary=True)
        sql = """
            SELECT t.*, p.nama, p.unit, p.aktif
            FROM tagihan t
            JOIN penghuni p ON t.id_penghuni = p.id_penghuni
            ORDER BY t.id_tagihan
        """
        cursor.execute(sql)
        rows = cursor.fetchall()
        cursor.close()
        return [self._baris_ke_tagihan(r) for r in rows]

    def simpan_pembayaran(self, pembayaran: PembayaranIuran) -> None:
        cursor = self.__conn.cursor()
        sql = """
            INSERT INTO pembayaran_iuran (id_pembayaran, id_tagihan, tanggal_bayar, jumlah_bayar)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                id_tagihan = VALUES(id_tagihan),
                tanggal_bayar = VALUES(tanggal_bayar),
                jumlah_bayar = VALUES(jumlah_bayar)
        """
        cursor.execute(
            sql,
            (
                pembayaran.id_pembayaran,
                pembayaran.id_tagihan,
                pembayaran.tanggal_bayar,
                pembayaran.jumlah_bayar,
            ),
        )
        self.__conn.commit()
        cursor.close()

    def riwayat_pembayaran(self) -> list[dict]:
        cursor = self.__conn.cursor(dictionary=True)
        sql = """
            SELECT
                pm.id_pembayaran,
                pm.id_tagihan,
                pm.tanggal_bayar,
                pm.jumlah_bayar,
                t.periode,
                p.nama AS nama_penghuni,
                p.unit
            FROM pembayaran_iuran pm
            JOIN tagihan t ON pm.id_tagihan = t.id_tagihan
            JOIN penghuni p ON t.id_penghuni = p.id_penghuni
            ORDER BY pm.id_pembayaran DESC
        """
        cursor.execute(sql)
        rows = cursor.fetchall()
        cursor.close()
        return rows


    def hapus_tagihan(self, id_tagihan: str) -> bool:
        conn = self._connect()
        cur = conn.cursor()
        try:
            cur.execute("DELETE FROM pembayaran WHERE id_tagihan = %s", (id_tagihan,))
            cur.execute("DELETE FROM tagihan WHERE id_tagihan = %s", (id_tagihan,))
            conn.commit()
            return cur.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close()
            conn.close()
