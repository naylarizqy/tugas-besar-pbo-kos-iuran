class PembayaranIuran:
    def __init__(self, id_pembayaran: str, id_tagihan: str, tanggal_bayar: str, jumlah_bayar: float):
        if jumlah_bayar <= 0:
            raise ValueError("Jumlah bayar harus lebih dari 0.")
        self.__id_pembayaran = id_pembayaran
        self.__id_tagihan = id_tagihan
        self.__tanggal_bayar = tanggal_bayar
        self.__jumlah_bayar = float(jumlah_bayar)

    @property
    def id_pembayaran(self) -> str:
        return self.__id_pembayaran

    @property
    def id_tagihan(self) -> str:
        return self.__id_tagihan

    @property
    def tanggal_bayar(self) -> str:
        return self.__tanggal_bayar

    @property
    def jumlah_bayar(self) -> float:
        return self.__jumlah_bayar