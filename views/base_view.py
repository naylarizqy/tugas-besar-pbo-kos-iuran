from abc import ABC, abstractmethod


class BaseView(ABC):
    @abstractmethod
    def tampilkan_daftar(self, items: list) -> None:
        pass

    @abstractmethod
    def tampilkan_pesan(self, pesan: str) -> None:
        pass

    @abstractmethod
    def minta_input(self, label: str) -> str:
        pass