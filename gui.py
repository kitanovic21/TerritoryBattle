import tkinter as tk
from tkinter import messagebox

from igra import Stanje, PALETA, P1, P2, protivnik
from racunar import izaberi_potez

from igra import Stanje, PALETA, P1, P2, protivnik

# ---------- boje i fontovi interfejsa ----------
POZADINA = "#EEF1F5"
KARTICA = "#FFFFFF"
TEKST = "#1F2937"
SIVO = "#6B7280"
AKCENT = "#4F77C9"
AKCENT_TAMNO = "#3B5FA8"
NEAKTIVNO = "#E5E7EB"

FONT = "Segoe UI"


def napravi_dpi_svesnim():
    """Na Windows-u bez ovoga sistem rasteže prozor i sve je mutno."""
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass   # nije Windows ili starija verzija – nema veze


class Izbor(tk.Frame):
    """Red dugmića od kojih je uvek tačno jedno izabrano."""

    def __init__(self, roditelj, promenljiva, opcije, na_promenu=None):
        super().__init__(roditelj, bg=KARTICA)
        self.promenljiva = promenljiva
        self.na_promenu = na_promenu
        self.dugmici = {}
        for vrednost, tekst in opcije:
            d = tk.Label(self, text=tekst, font=(FONT, 10), padx=14, pady=6, cursor="hand2")
            d.pack(side="left", padx=(0, 6))
            d.bind("<Button-1>", lambda e, v=vrednost: self.izaberi(v))
            self.dugmici[vrednost] = d
        # kad se promenljiva promeni (bilo odakle), osveži boje dugmića
        promenljiva.trace_add("write", lambda *_: self.osvezi())
        self.osvezi()

    def izaberi(self, vrednost):
        self.promenljiva.set(vrednost)
        if self.na_promenu:
            self.na_promenu()

    def osvezi(self):
        for vrednost, d in self.dugmici.items():
            if vrednost == self.promenljiva.get():
                d.config(bg=AKCENT, fg="white")
            else:
                d.config(bg=NEAKTIVNO, fg=TEKST)


class StartEkran(tk.Frame):
    def __init__(self, root, na_start):
        super().__init__(root, bg=POZADINA, padx=40, pady=30)
        self.na_start = na_start

        self.n = tk.IntVar(value=10)
        self.k = tk.IntVar(value=8)
        self.prvi_igrac = tk.IntVar(value=P1)
        self.prvi_ko = tk.StringVar(value="covek")

        # naslov
        tk.Label(self, text="Borba za teritoriju", font=(FONT, 22, "bold"),
                 bg=POZADINA, fg=TEKST).pack()
        tk.Label(self, text="Territory Duel", font=(FONT, 11),
                 bg=POZADINA, fg=SIVO).pack(pady=(0, 20))

        # bela kartica u kojoj su sva podešavanja
        kartica = tk.Frame(self, bg=KARTICA, padx=28, pady=24,
                           highlightbackground="#D8DDE5", highlightthickness=1)
        kartica.pack()

        # --- veličina table ---
        self.naslov_sekcije(kartica, "Veličina table (N)", "od 2 do 30")
        self.velicina = tk.IntVar(value=10)
        Izbor(kartica, self.velicina,
              [(6, "Mala 6×6"), (10, "Srednja 10×10"), (15, "Velika 15×15"), (20, "Ogromna 20×20")],
              na_promenu=lambda: self.n.set(self.velicina.get())).pack(anchor="w")
        red = tk.Frame(kartica, bg=KARTICA)
        red.pack(anchor="w", pady=(8, 0))
        tk.Label(red, text="ili tačno:", font=(FONT, 10), bg=KARTICA, fg=SIVO).pack(side="left")
        tk.Scale(red, from_=2, to=30, orient="horizontal", variable=self.n, length=260,
                 bg=KARTICA, highlightthickness=0, troughcolor=NEAKTIVNO,
                 font=(FONT, 9), command=lambda _: self.velicina.set(self.n.get())).pack(side="left", padx=8)

        # --- broj boja ---
        self.naslov_sekcije(kartica, "Broj boja (K)", "od 2 do 15")
        tk.Scale(kartica, from_=2, to=15, orient="horizontal", variable=self.k, length=340,
                 bg=KARTICA, highlightthickness=0, troughcolor=NEAKTIVNO,
                 font=(FONT, 9), command=lambda _: self.nacrtaj_boje()).pack(anchor="w")
        self.prikaz_boja = tk.Canvas(kartica, height=22, width=15 * 24,
                                     bg=KARTICA, highlightthickness=0)
        self.prikaz_boja.pack(anchor="w", pady=(4, 0))
        self.nacrtaj_boje()

        # --- ko igra prvi ---
        self.naslov_sekcije(kartica, "Prvi na potezu")
        Izbor(kartica, self.prvi_igrac, [(P1, "●  P1 (crni)"), (P2, "○  P2 (beli)")]).pack(anchor="w")

        self.naslov_sekcije(kartica, "Prvi igra")
        Izbor(kartica, self.prvi_ko, [("covek", "Čovek"), ("racunar", "Računar")]).pack(anchor="w")

        # --- dugme za početak ---
        dugme = tk.Label(self, text="Započni igru", font=(FONT, 13, "bold"),
                         bg=AKCENT, fg="white", padx=30, pady=10, cursor="hand2")
        dugme.pack(pady=(22, 0))
        dugme.bind("<Button-1>", lambda e: self.klik_start())
        dugme.bind("<Enter>", lambda e: dugme.config(bg=AKCENT_TAMNO))
        dugme.bind("<Leave>", lambda e: dugme.config(bg=AKCENT))

    def naslov_sekcije(self, roditelj, tekst, opseg=None):
        red = tk.Frame(roditelj, bg=KARTICA)
        red.pack(anchor="w", fill="x", pady=(14, 6))
        tk.Label(red, text=tekst, font=(FONT, 11, "bold"), bg=KARTICA, fg=TEKST).pack(side="left")
        if opseg:
            tk.Label(red, text=f"  ({opseg})", font=(FONT, 10), bg=KARTICA, fg=SIVO).pack(side="left")

    def nacrtaj_boje(self):
        """Prikazuje koje će se boje koristiti za izabrano K."""
        c = self.prikaz_boja
        c.delete("all")
        for i in range(self.k.get()):
            c.create_rectangle(i * 24, 2, i * 24 + 20, 20, fill=PALETA[i], outline="")

    def klik_start(self):
        try:
            n = self.n.get()
            k = self.k.get()
        except tk.TclError:
            messagebox.showerror("Greška", "N i K moraju biti celi brojevi.")
            return
        if not (2 <= n <= 30):
            messagebox.showerror("Greška", "N mora biti između 2 i 30.")
            return
        if not (2 <= k <= 15):
            messagebox.showerror("Greška", "K mora biti između 2 i 15.")
            return

        prvi = self.prvi_igrac.get()
        if self.prvi_ko.get() == "racunar":
            racunar = prvi
        else:
            racunar = protivnik(prvi)
        self.na_start(n, k, prvi, racunar)


class EkranIgre(tk.Frame):
    def __init__(self, root, stanje, racunar, na_novu_igru):
        super().__init__(root, bg=POZADINA, padx=20, pady=15)
        self.stanje = stanje
        self.racunar = racunar
        self.na_novu_igru = na_novu_igru

        # koliko je ekran "gust" (100% = 1.0, 150% = 1.5) da tabla ne bi bila sitna
        self.skala = root.winfo_fpixels("1i") / 96
        najvise = min(560 * self.skala, root.winfo_screenheight() * 0.7)
        self.vel = int(max(14 * self.skala, min(48 * self.skala, najvise // stanje.n)))
        self.razmak = max(2, int(3 * self.skala)) if self.vel > 20 else 2

        self.info = tk.Label(self, bg=POZADINA, fg=TEKST, font=(FONT, 12))
        self.info.pack(pady=(0, 8))

        strana = stanje.n * self.vel + self.razmak
        self.platno = tk.Canvas(self, width=strana, height=strana,
                                bg="white", highlightthickness=0)
        self.platno.pack()

        self.kvadratic = int(40 * self.skala)   # širina jedne boje u paleti
        self.korak = int(46 * self.skala)       # razmak između početaka boja
        self.paleta = tk.Canvas(self, width=max(strana, stanje.k * self.korak),
                                height=int(40 * self.skala), bg=POZADINA, highlightthickness=0)
        self.paleta.pack(pady=(10, 0))
        self.paleta.bind("<Button-1>", self.klik_paleta)

        nova = tk.Label(self, text="Nova igra", font=(FONT, 10), bg=NEAKTIVNO, fg=TEKST,
                        padx=14, pady=5, cursor="hand2")
        nova.pack(pady=(12, 0))
        nova.bind("<Button-1>", lambda e: self.na_novu_igru())

        self.osvezi()

    def osvezi(self):
        self.nacrtaj_tablu()
        self.nacrtaj_paletu()

        p1 = len(self.stanje.region(P1))
        p2 = len(self.stanje.region(P2))
        kraj, pobednik = self.stanje.kraj_igre()

        if kraj:
            if pobednik == 0:
                tekst = "Nerešeno!"
            else:
                tekst = f"Pobednik je P{pobednik}!"
            self.info.config(text=f"{tekst}    P1: {p1}   P2: {p2}", font=(FONT, 14, "bold"))
            messagebox.showinfo("Kraj igre", f"{tekst}\n\nP1: {p1} polja\nP2: {p2} polja")
            return

        ko = "računar" if self.stanje.na_potezu == self.racunar else "čovek"
        self.info.config(text=f"Na potezu: P{self.stanje.na_potezu} ({ko})    P1: {p1}   P2: {p2}")

        if self.stanje.na_potezu == self.racunar:
            self.after(700, self.potez_racunara)

    def klik_paleta(self, dogadjaj):
        # 1) da li čovek sme sada da igra
        if self.stanje.kraj_igre()[0]:
            return
        if self.stanje.na_potezu == self.racunar:
            return

        # 2) na koju boju je kliknuo (x koordinata -> indeks boje)
        boja = int((dogadjaj.x - 4) // self.korak)
        if boja < 0 or boja >= self.stanje.k:
            return
        if dogadjaj.x - 4 - boja * self.korak > self.kvadratic:
            return      # klik u razmak između dve boje

        # 3) provera ispravnosti poteza
        if not self.stanje.je_dozvoljen(boja):
            messagebox.showwarning("Nedozvoljen potez",
                                   "Tom bojom ne osvajate nijedno novo polje.\n"
                                   "Izaberite boju koja nije precrtana.")
            return

        # 4) odigraj i ponovo nacrtaj
        self.stanje = self.stanje.odigraj(boja)
        self.osvezi()

    def potez_racunara(self):
        if not self.winfo_exists():
            return      # u međuvremenu je kliknuto "Nova igra" i ekran je obrisan
        if self.stanje.kraj_igre()[0]:
            return
        boja = izaberi_potez(self.stanje)
        self.stanje = self.stanje.odigraj(boja)
        self.osvezi()

    def nacrtaj_tablu(self):
        p = self.platno
        v = self.vel
        g = self.razmak
        n = self.stanje.n
        p.delete("all")

        for r in range(n):
            for c in range(n):
                polje = self.stanje.tabla[r][c]
                x = c * v + g
                y = r * v + g
                p.create_rectangle(x, y, x + v - g, y + v - g,
                                   fill=PALETA[polje.boja], outline="")

                cx = x + (v - g) / 2
                cy = y + (v - g) / 2

                if (r, c) == (0, 0) or (r, c) == (n - 1, n - 1):
                    je_p1 = (r, c) == (0, 0)
                    rad = (v - g) * 0.35
                    p.create_oval(cx - rad, cy - rad, cx + rad, cy + rad,
                                  fill="black" if je_p1 else "white", outline="black")
                    if v >= 24 * self.skala:
                        p.create_text(cx, cy, text="P1" if je_p1 else "P2",
                                      fill="white" if je_p1 else "black",
                                      font=(FONT, -max(6, v // 4), "bold"))
                elif polje.vlasnik != 0:
                    rad = max(2, (v - g) * 0.1)
                    boja = "black" if polje.vlasnik == P1 else "white"
                    p.create_oval(cx - rad, cy - rad, cx + rad, cy + rad,
                                  fill=boja, outline="black")

    def nacrtaj_paletu(self):
        p = self.paleta
        p.delete("all")
        s = self.skala
        dozvoljene = self.stanje.dozvoljeni_potezi()
        for i in range(self.stanje.k):
            x = i * self.korak + 4
            p.create_rectangle(x, 4, x + self.kvadratic, 4 + 28 * s, fill=PALETA[i], outline="")
            if i not in dozvoljene:
                sx = x + self.kvadratic / 2
                sy = 4 + 14 * s
                d = 6 * s
                p.create_line(sx - d, sy - d, sx + d, sy + d, width=2)
                p.create_line(sx + d, sy - d, sx - d, sy + d, width=2)


class Aplikacija:
    def __init__(self):
        napravi_dpi_svesnim()          # MORA pre tk.Tk()
        self.root = tk.Tk()
        self.root.title("Borba za teritoriju")
        self.root.configure(bg=POZADINA)

        self.ekran = StartEkran(self.root, self.zapocni_igru)
        self.ekran.pack()

    def zapocni_igru(self, n, k, prvi, racunar):
        self.ekran.destroy()
        stanje = Stanje.pocetno(n, k, prvi)
        self.ekran = EkranIgre(self.root, stanje, racunar, self.prikazi_meni)
        self.ekran.pack()

    def prikazi_meni(self):
        self.ekran.destroy()
        self.ekran = StartEkran(self.root, self.zapocni_igru)
        self.ekran.pack()

    def pokreni(self):
        self.root.mainloop()