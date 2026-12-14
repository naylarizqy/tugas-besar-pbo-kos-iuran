from datetime import date, datetime


def _normalisasi_tanggal(nilai) -> str:
    if isinstance(nilai, (datetime, date)):
        return nilai.strftime("%Y-%m-%d")
    return str(nilai)


class Tagihan:
    def __init__(
        self,
        id_tagihan: str,
        penghuni,
        periode: str,
        nominal_dasar: float,
        denda: float = 0.0,
        lunas: bool = False,
    ):
        if nominal_dasar <= 0:
            raise ValueError("Nominal dasar tagihan harus lebih dari 0.")
        self.__id_tagihan = id_tagihan
        self.__penghuni = penghuni
        self.__periode = periode
        self.__nominal_dasar = float(nominal_dasar)
        self.__denda = float(denda)
        self.__lunas = bool(lunas)

    @property
    def id_tagihan(self) -> str:
        return self.__id_tagihan

    @property
    def penghuni(self):
        return self.__penghuni

    @property
    def periode(self) -> str:
        return self.__periode

    @property
    def nominal_dasar(self) -> float:
        return self.__nominal_dasar

    @property
    def denda(self) -> float:
        return self.__denda

    @property
    def status_lunas(self) -> bool:
        return self.__lunas

    def _set_denda(self, denda: float) -> None:
        self.__denda = float(denda)

    def hitung_total_bayar(self, tanggal_bayar: str) -> float:
        return self.__nominal_dasar + self.__denda

    def proses_bayar(self, nominal: float, tanggal_bayar: str) -> float:
        if self.__lunas:
            raise ValueError("Tagihan ini sudah lunas.")
        if nominal <= 0:
            raise ValueError("Nominal pembayaran harus lebih dari 0.")

        tgl_str = _normalisasi_tanggal(tanggal_bayar)
        total = self.hitung_total_bayar(tgl_str)
        if nominal < total:
            raise ValueError(f"Nominal kurang. Total tagihan adalah Rp{total:,.0f}.")

        self.__lunas = True
        return total


class TagihanBulanan(Tagihan):
    def __init__(
        self,
        id_tagihan: str,
        penghuni,
        periode: str,
        nominal_dasar: float,
        jatuh_tempo: str,
        denda: float = 0.0,
        lunas: bool = False,
    ):
        super().__init__(id_tagihan, penghuni, periode, nominal_dasar, denda, lunas)
        self.__jatuh_tempo = _normalisasi_tanggal(jatuh_tempo)  # Format: YYYY-MM-DD

    @property
    def jatuh_tempo(self) -> str:
        return self.__jatuh_tempo

    def hitung_total_bayar(self, tanggal_bayar: str) -> float:
        tgl_str = _normalisasi_tanggal(tanggal_bayar)
        denda = self.nominal_dasar * 0.05 if tgl_str > self.__jatuh_tempo else 0.0
        self._set_denda(denda)
        return self.nominal_dasar + denda


class TagihanTambahan(Tagihan):
    def __init__(
        self,
        id_tagihan: str,
        penghuni,
        periode: str,
        nominal_dasar: float,
        keterangan: str,
        denda: float = 0.0,
        lunas: bool = False,
    ):
        super().__init__(id_tagihan, penghuni, periode, nominal_dasar, denda, lunas)
        self.__keterangan = keterangan

    @property
    def keterangan(self) -> str:
        return self.__keterangan

    def hitung_total_bayar(self, tanggal_bayar: str) -> float:
        self._set_denda(0.0)
        return self.nominal_dasar