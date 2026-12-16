import csv
import os
import flet as ft
import src.kutuphane as kutuphane


def kayitlari_kaydet(kayitlar: list[kutuphane.Eser]) -> None:
    """Tüm kayıt listesini CSV dosyasına yeniden yazar."""
    klasor = os.path.dirname(kutuphane.VERI_DOSYASI)
    if klasor:
        os.makedirs(klasor, exist_ok=True)

    with open(kutuphane.VERI_DOSYASI, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(kutuphane.BASLIKLAR)
        for eser in kayitlar:
            writer.writerow(eser.ozet_satiri())


def main(page: ft.Page):
    page.title = "Film & Kitap Arşivi"
    page.scroll = ft.ScrollMode.AUTO
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#000000"
    page.padding = 0

    def tema_degistir(e):
        if page.theme_mode == ft.ThemeMode.DARK:
            page.theme_mode = ft.ThemeMode.LIGHT
            page.bgcolor = "#FFFFFF"
            tema_butonu.content = "Siyah Tema"
        else:
            page.theme_mode = ft.ThemeMode.DARK
            page.bgcolor = "#000000"
            tema_butonu.content = "Beyaz Tema"
        page.update()

    tema_butonu = ft.Button("Beyaz Tema", on_click=tema_degistir)

    ad_alani = ft.TextField(label="Film Adı")
    puan_alani = ft.TextField(label="Puan (0-10 arası)")
    durum_yazisi = ft.Text("")
    liste_kolonu = ft.Column(spacing=10)

    # Düzenleme paneli alanları
    duzenlenen_indeks: int | None = None
    duzenle_tur = ft.Dropdown(
        label="Tür",
        options=[
            ft.DropdownOption("Film"),
            ft.DropdownOption("Kitap"),
        ],
        value="Film",
    )
    duzenle_ad = ft.TextField(label="Ad")
    duzenle_puan = ft.TextField(label="Puan (0-10 arası)")
    duzenle_uyari = ft.Text("")

    def etiket_guncelle(e=None):
        tur = tur_secimi.value or "Film"
        ad_alani.label = f"{tur} Adı"
        page.update()

    tur_secimi = ft.Dropdown(
        label="Tür",
        options=[
            ft.DropdownOption("Film"),
            ft.DropdownOption("Kitap"),
        ],
        value="Film",
        on_select=etiket_guncelle,
    )

    def duzenlemeyi_ac(index: int, eser: kutuphane.Eser):
        nonlocal duzenlenen_indeks
        duzenlenen_indeks = index
        duzenle_tur.value = eser.tur if eser.tur in ("Film", "Kitap") else "Film"
        duzenle_ad.value = eser.ad
        duzenle_puan.value = str(eser.puan)
        duzenle_uyari.value = ""
        duzenle_karti.visible = True
        page.update()

    def duzenlemeyi_kapat(e=None):
        nonlocal duzenlenen_indeks
        duzenlenen_indeks = None
        duzenle_uyari.value = ""
        duzenle_karti.visible = False
        page.update()

    def degisikligi_kaydet(e):
        nonlocal duzenlenen_indeks
        if duzenlenen_indeks is None:
            return

        yeni_ad = (duzenle_ad.value or "").strip()
        puan_ham = (duzenle_puan.value or "").strip().replace(",", ".")

        if not yeni_ad:
            duzenle_uyari.value = "Ad alanı boş bırakılamaz."
            page.update()
            return

        try:
            yeni_puan = float(puan_ham)
            if not (0 <= yeni_puan <= 10):
                duzenle_uyari.value = "Puan 0 ile 10 arasında olmalı."
                page.update()
                return
        except ValueError:
            duzenle_uyari.value = "Geçerli bir sayısal puan girin."
            page.update()
            return

        kayitlar = kutuphane.eserleri_yukle()
        if 0 <= duzenlenen_indeks < len(kayitlar):
            kayitlar[duzenlenen_indeks] = kutuphane.Eser(
                duzenle_tur.value or "Film", yeni_ad, yeni_puan
            )
            kayitlari_kaydet(kayitlar)
            durum_yazisi.value = f"'{yeni_ad}' güncellendi!"

        duzenlenen_indeks = None
        duzenle_karti.visible = False
        listeyi_yenile()

    def kaydi_sil(e):
        nonlocal duzenlenen_indeks
        if duzenlenen_indeks is None:
            return

        kayitlar = kutuphane.eserleri_yukle()
        if 0 <= duzenlenen_indeks < len(kayitlar):
            silinen = kayitlar.pop(duzenlenen_indeks)
            kayitlari_kaydet(kayitlar)
            durum_yazisi.value = f"'{silinen.ad}' arşivden silindi."

        duzenlenen_indeks = None
        duzenle_karti.visible = False
        listeyi_yenile()

    duzenle_karti = ft.Column(
        visible=False,
        controls=[
            ft.Divider(),
            ft.Text("Kaydı Düzenle", size=18),
            duzenle_tur,
            duzenle_ad,
            duzenle_puan,
            duzenle_uyari,
            ft.Row(
                wrap=True,
                controls=[
                    ft.Button("Değişiklikleri Kaydet", on_click=degisikligi_kaydet),
                    ft.Button("Kaydı Sil", on_click=kaydi_sil),
                    ft.Button("İptal", on_click=duzenlemeyi_kapat),
                ],
            ),
        ],
    )

    def listeyi_yenile():
        liste_kolonu.controls.clear()
        kayitlar = kutuphane.eserleri_yukle()
        if not kayitlar:
            liste_kolonu.controls.append(ft.Text("Henüz kayıt yok."))
        else:
            for idx, eser in enumerate(kayitlar):
                satir_metni = ft.Text(
                    f"{idx + 1}. [{eser.tur}] {eser.ad} - Puan: {eser.puan}/10",
                    expand=True,
                )
                duzenle_btn = ft.Button(
                    "Düzenle",
                    on_click=lambda e, i=idx, item=eser: duzenlemeyi_ac(i, item),
                )
                liste_kolonu.controls.append(
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[satir_metni, duzenle_btn],
                    )
                )
        page.update()

    def kaydet_tiklandi(e):
        ad = (ad_alani.value or "").strip()
        puan_ham = (puan_alani.value or "").strip().replace(",", ".")

        if not ad:
            durum_yazisi.value = f"Lütfen bir {tur_secimi.value or 'eser'} adı girin."
            page.update()
            return

        try:
            puan = float(puan_ham)
            if not (0 <= puan <= 10):
                durum_yazisi.value = "Puan 0 ile 10 arasında olmalı."
                page.update()
                return
        except ValueError:
            durum_yazisi.value = "Geçerli bir sayısal puan girin."
            page.update()
            return

        yeni_kayit = kutuphane.Eser(tur_secimi.value, ad, puan)
        kutuphane.eser_kaydet(yeni_kayit)

        ad_alani.value = ""
        puan_alani.value = ""
        durum_yazisi.value = f"'{ad}' arşive eklendi!"
        listeyi_yenile()

    kaydet_butonu = ft.Button("Arşive Ekle", on_click=kaydet_tiklandi)

    icerik = ft.SafeArea(
        content=ft.Container(
            padding=16,
            content=ft.Column(
                spacing=12,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Text("Kişisel Film & Kitap Arşivi", size=20, expand=True),
                            tema_butonu,
                        ],
                    ),
                    tur_secimi,
                    ad_alani,
                    puan_alani,
                    kaydet_butonu,
                    durum_yazisi,
                    duzenle_karti,
                    ft.Divider(),
                    ft.Text("Kayıtlı Arşiv", size=18),
                    liste_kolonu,
                ],
            ),
        )
    )

    page.add(icerik)
    listeyi_yenile()


ft.run(main)