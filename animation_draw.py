import tkinter as tk
from tkinter import ttk
import random
import math


class Top:
    def __init__(self, tuval, x, y, yaricap, renk, temel_vx, temel_vy, hiz_faktoru=1.0, hareketli=True):
        # Top nesnesinin temel özellikleri
        self.tuval = tuval
        self.yaricap = yaricap
        self.x = x
        self.y = y
        self.renk = renk
        # temel hız bileşenleri (yön ve büyüklük)
        self.temel_vx = temel_vx
        self.temel_vy = temel_vy
        self.hiz_faktoru = hiz_faktoru
        # anlık hız bileşenleri (her karede uygulanacak)
        if hareketli:
            self.vx = self.temel_vx * self.hiz_faktoru
            self.vy = self.temel_vy * self.hiz_faktoru
        else:
            # dondurulmuş durum
            self.vx = 0
            self.vy = 0

        x1 = self.x - self.yaricap
        y1 = self.y - self.yaricap
        x2 = self.x + self.yaricap
        y2 = self.y + self.yaricap
        self.nesne_id = tuval.create_oval(x1, y1, x2, y2, fill=self.renk, outline="black")

    def hiz_faktorunu_ayarla(self, yeni_faktor, calisiyor):
        # hız faktörünü güncelle ve eğer animasyon çalışıyorsa anlık hızları set et
        self.hiz_faktoru = yeni_faktor
        if calisiyor:
            self.vx = self.temel_vx * self.hiz_faktoru
            self.vy = self.temel_vy * self.hiz_faktoru

    def dondur(self):
        # hareketi durdur (temel hız değerlerini sakla)
        self.vx = 0
        self.vy = 0

    def devam_et(self):
        # kaydedilmiş temel hız ve faktöre göre hareketi sürdür
        self.vx = self.temel_vx * self.hiz_faktoru
        self.vy = self.temel_vy * self.hiz_faktoru

    def hareket_et(self, genislik, yukseklik):
        # pozisyonu güncelle
        self.x += self.vx
        self.y += self.vy

        # kenara çarpma durumları
        if self.x - self.yaricap <= 0 and self.vx < 0:
            self.vx = -self.vx
            self.temel_vx = -self.temel_vx
            self.x = self.yaricap
        if self.x + self.yaricap >= genislik and self.vx > 0:
            self.vx = -self.vx
            self.temel_vx = -self.temel_vx
            self.x = genislik - self.yaricap
        if self.y - self.yaricap <= 0 and self.vy < 0:
            self.vy = -self.vy
            self.temel_vy = -self.temel_vy
            self.y = self.yaricap
        if self.y + self.yaricap >= yukseklik and self.vy > 0:
            self.vy = -self.vy
            self.temel_vy = -self.temel_vy
            self.y = yukseklik - self.yaricap

        # tuval üzerindeki ovali yeni konuma taşı
        x1 = self.x - self.yaricap
        y1 = self.y - self.yaricap
        x2 = self.x + self.yaricap
        y2 = self.y + self.yaricap
        self.tuval.coords(self.nesne_id, x1, y1, x2, y2)


class Uygulama:
    def __init__(self, kok):
        self.kok = kok
        kok.title("Animasyonlu Çizim Ekranı")

        self.hiz_faktoru = 1.0
        self.calisiyor = False
        self.toplar = []

        self.kurulum_arayuzu()

        self.kare_suresi_ms = 20  # ~50 FPS

    def kurulum_arayuzu(self):
        mainframe = ttk.Frame(self.kok, padding=8)
        mainframe.grid(column=0, row=0, sticky=(tk.N, tk.W, tk.E, tk.S))

        # Controls area placed below the canvas to match requested layout
        ctrl_area = ttk.Frame(mainframe)
        ctrl_area.grid(column=0, row=1, columnspan=2, sticky=(tk.W, tk.E), pady=(8,0))

        # Left: size previews and color squares (stacked vertically)
        left_ctrl = ttk.Frame(ctrl_area)
        left_ctrl.grid(column=0, row=0, sticky=(tk.W, tk.N))

        # Boyut önizlemeleri (üç adet daire)
        self.boyut_var = tk.StringVar(value="medium")
        preview_frame = ttk.Frame(left_ctrl)
        preview_frame.grid(column=0, row=0, sticky=(tk.W, tk.N))
        self.boyut_onizlemeleri = {}
        boyutlar = [("small", 10), ("medium", 18), ("large", 28)]
        for i, (anahtar, r) in enumerate(boyutlar):
            cv = tk.Canvas(preview_frame, width=80, height=60, bg="#f0f0f0", highlightthickness=0)
            cv.grid(column=i, row=0, padx=6, pady=2)
            cx = 40
            cy = 30
            cv.create_oval(cx - r, cy - r, cx + r, cy + r, fill="#808080", outline="#606060")
            cv.bind("<Button-1>", lambda e, k=anahtar: self.sec_boyut(k))
            self.boyut_onizlemeleri[anahtar] = cv

        # Önizlemelerin altında renk kareleri
        color_frame = ttk.Frame(left_ctrl)
        color_frame.grid(column=0, row=1, sticky=(tk.W, tk.N), pady=(6,0))
        self.renk_var = tk.StringVar(value="red")
        renkler = [("red", "Kırmızı"), ("green", "Yeşil"), ("blue", "Mavi")]
        for i, (col, label) in enumerate(renkler):
            b = tk.Button(color_frame, bg=col, width=4, height=2, command=lambda c=col: self.sec_renk(c))
            b.grid(column=i, row=0, padx=18)

        # Orta bölüm: adet girişi ve Top Ekle butonu
        middle_ctrl = ttk.Frame(ctrl_area)
        middle_ctrl.grid(column=1, row=0, sticky=(tk.W, tk.N), padx=(20,0))
        ttk.Label(middle_ctrl, text="Adet:").grid(column=0, row=0, sticky=tk.W)
        self.adet_var = tk.IntVar(value=1)
        self.adet_giris = ttk.Entry(middle_ctrl, width=6, textvariable=self.adet_var)
        self.adet_giris.grid(column=0, row=1, sticky=tk.W, pady=(2,0))
        add_btn = ttk.Button(middle_ctrl, text="Top Ekle", command=self.ui_ekle_toplar)
        add_btn.grid(column=0, row=2, pady=(6,0))

        # Sağ bölüm: işlem butonları yatay
        action_ctrl = ttk.Frame(ctrl_area)
        action_ctrl.grid(column=2, row=0, sticky=(tk.E, tk.N), padx=(40,0))
        self.start_btn = ttk.Button(action_ctrl, text="START", command=self.baslat)
        self.start_btn.grid(column=0, row=0, padx=6)
        self.stop_btn = ttk.Button(action_ctrl, text="STOP", command=self.durdur)
        self.stop_btn.grid(column=1, row=0, padx=6)
        self.reset_btn = ttk.Button(action_ctrl, text="RESET", command=self.sifirla)
        self.reset_btn.grid(column=2, row=0, padx=6)
        self.speed_btn = ttk.Button(action_ctrl, text="Speed Up", command=self.hizlandir)
        self.speed_btn.grid(column=3, row=0, padx=6)

        # Tuval (canvas)
        self.tuval_genisligi = 800
        self.tuval_yuksekligi = 500
        self.tuval = tk.Canvas(mainframe, width=self.tuval_genisligi, height=self.tuval_yuksekligi, bg="white")
        self.tuval.grid(column=1, row=0, padx=(10,0))

        # UI genişletilebilir olsun
        self.kok.columnconfigure(0, weight=1)
        self.kok.rowconfigure(0, weight=1)

        # ilk seçim çerçevelerini çiz
        self._guncelle_boyut_onizleme_cerceve()

    def sec_boyut(self, anahtar):
        self.boyut_var.set(anahtar)
        self._guncelle_boyut_onizleme_cerceve()

    def _guncelle_boyut_onizleme_cerceve(self):
        for k, cv in self.boyut_onizlemeleri.items():
            # önce varsa seçili kenarlığı temizle
            cv.delete("sel_border")
            if k == self.boyut_var.get():
                # seçili olanın etrafına çerçeve çiz
                cv.create_rectangle(2, 2, 78, 58, outline="#333333", width=2, tag="sel_border")

    def sec_renk(self, renk):
        self.renk_var.set(renk)

    def boyut_to_yaricap(self, boyut_anahtari):
        if boyut_anahtari == "small":
            return 10
        if boyut_anahtari == "medium":
            return 18
        return 28

    def rastgele_konum(self, r):
        x = random.uniform(r, self.tuval_genisligi - r)
        y = random.uniform(r, self.tuval_yuksekligi - r)
        return x, y

    def rastgele_temel_hiz(self, min_hiz=1.0, max_hiz=3.0):
        aci = random.uniform(0, 2 * math.pi)
        mag = random.uniform(min_hiz, max_hiz)
        vx = math.cos(aci) * mag
        vy = math.sin(aci) * mag
        return vx, vy

    def top_ekle(self, yaricap, renk, calisiyor):
        x, y = self.rastgele_konum(yaricap)
        temel_vx, temel_vy = self.rastgele_temel_hiz()
        top = Top(self.tuval, x, y, yaricap, renk, temel_vx, temel_vy, hiz_faktoru=self.hiz_faktoru, hareketli=calisiyor)
        self.toplar.append(top)

    def ui_ekle_toplar(self):
        try:
            adet = int(self.adet_var.get())
            if adet < 1:
                adet = 1
        except Exception:
            adet = 1

        boyut_anahtari = self.boyut_var.get()
        yaricap = self.boyut_to_yaricap(boyut_anahtari)
        renk = self.renk_var.get()

        for _ in range(adet):
            self.top_ekle(yaricap, renk, calisiyor=self.calisiyor)

        # eğer zaten çalışıyorsa döngü devam ediyor
        if self.calisiyor:
            pass

    def baslat(self):
        if not self.calisiyor:
            self.calisiyor = True
            # tüm topların hız faktörünü güncelle ve gerekiyorsa devam ettir
            for t in self.toplar:
                t.hiz_faktorunu_ayarla(self.hiz_faktoru, calisiyor=True)
                if t.vx == 0 and t.vy == 0:
                    t.devam_et()
            self.animasyon_dongusu()

    def durdur(self):
        if self.calisiyor:
            self.calisiyor = False
            # tüm topları dondur
            for t in self.toplar:
                t.dondur()

    def sifirla(self):
        # tuval üzerindeki tüm topları sil ve durumu sıfırla
        for t in self.toplar:
            try:
                self.tuval.delete(t.nesne_id)
            except Exception:
                pass
        self.toplar.clear()
        self.hiz_faktoru = 1.0

    def hizlandir(self):
        # hız faktörünü kümülatif olarak artır
        self.hiz_faktoru *= 1.25
        for t in self.toplar:
            # yeni faktörü uygula; eğer animasyon çalışıyorsa anlık hızlar güncellenecek
            t.hiz_faktorunu_ayarla(self.hiz_faktoru, calisiyor=self.calisiyor)

    def animasyon_dongusu(self):
        if not self.calisiyor:
            return

        # her topu hareket ettir
        for t in self.toplar:
            t.hareket_et(self.tuval_genisligi, self.tuval_yuksekligi)

        # sonraki kareyi planla
        self.kok.after(self.kare_suresi_ms, self.animasyon_dongusu)


def ana():
    kok = tk.Tk()
    uygulama = Uygulama(kok)
    kok.mainloop()


if __name__ == "__main__":
    ana()
