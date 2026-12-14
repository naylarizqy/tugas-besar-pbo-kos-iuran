class Penghuni:
    def __init__(self, id_penghuni: str, nama: str, unit: str, aktif: bool = True):
        if not id_penghuni.strip() or not nama.strip() or not unit.strip():
            raise ValueError("ID penghuni, nama, dan unit kamar tidak boleh kosong.")
        self.__id_penghuni = id_penghuni
        self.__nama = nama
        self.__unit = unit
        self.__aktif = aktif

    @property
    def id_penghuni(self) -> str:
        return self.__id_penghuni

    @property
    def nama(self) -> str:
        return self.__nama

    @property
    def unit(self) -> str:
        return self.__unit

    @property
    def aktif(self) -> bool:
        return self.__aktif

    def nonaktifkan(self) -> None:
        if not self.__aktif:
            raise ValueError("Penghuni sudah berstatus nonaktif.")
        self.__aktif = False