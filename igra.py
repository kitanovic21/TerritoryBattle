from dataclasses import dataclass
import random

NEUTRALNO = 0
P1 = 1
P2 = 2

PALETA = [
    "#E96F50", "#F4CA58", "#A7D36A", "#9671C4", "#F49D4C",
    "#43B9C6", "#4F77C9", "#DD6AA8", "#8D6E63", "#26A69A",
    "#C0CA33", "#EF5350", "#7E57C2", "#90A4AE", "#FFB74D",
]

@dataclass
class Polje:
    boja:int
    vlasnik: int = NEUTRALNO

def protivnik(igrac):
    return P2 if igrac == P1 else P1

class Stanje:
    def __init__(self, n, k, tabla, na_potezu=P1):
        self.n = n
        self.k = k
        self.tabla = tabla
        self.na_potezu = na_potezu # P1 ili P2

        self.regioni = {P1: set(), P2: set()}
        self.granice = {P1: set(), P2: set()}
        self.izracunaj_regione()

    @staticmethod
    def pocetno(n,k, prvi=P1):
        if not(2 <= n <= 30 and 2<= k <= 15):
            raise ValueError("N mora biti između 2 i 30, K mora biti između 2 i 15")

        tabla = [[Polje(random.randrange(k)) for _ in range(n)] for _ in range(n)]
        tabla[0][0].vlasnik = P1
        tabla[n-1][n-1].vlasnik = P2
        return Stanje(n, k, tabla, prvi)

    # radi ili postavljanje pocetnog stanja ili rekonstrukciju vec zapocete igre, jer kasnije u drugoj fazi se cuvaju igre
    def izracunaj_regione(self):
        # prolazimo kroz matricu i smestamo polja u odgovarajuci set ukoliko pripadaju nekom igracu
        self.regioni = {P1: set(), P2: set()}
        for r in range(self.n):
            for c in range(self.n):
                v = self.tabla[r][c].vlasnik
                if v != NEUTRALNO:
                    self.regioni[v].add((r, c))

        # izdvajanje suseda granice regiona
        for igrac in (P1, P2):
            granica = set()
            for r, c in self.regioni[igrac]:
                for sused in self.susedi(r, c):
                    if sused not in self.regioni[igrac]:
                        granica.add(sused)
            self.granice[igrac] = granica

    def dozvoljeni_potezi(self, igrac=None):
        if igrac is None:
            igrac = self.na_potezu
        boje = set()
        for r, c in self.region(igrac):
            for nr, nc in self.susedi(r, c):
                sused = self.tabla[nr][nc]
                if sused.vlasnik != igrac:
                    boje.add(sused.boja)
        return sorted(boje)

    def je_dozvoljen(self, boja, igrac=None):
        return boja in self.dozvoljeni_potezi(igrac)

    def susedi(self, r, c):
        rezultat = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.n and 0 <= nc < self.n:
                rezultat.append((nr, nc))
        return rezultat

    def region(self, igrac):
        return self.regioni[igrac]

    def velicina(self, igrac):
        return len(self.regioni[igrac])

    # regioni dva igraca imaju dodirnih tacaka, tj neka njihova polja su susedi
    def regioni_se_dodiruju(self):
        return any(p in self.regioni[protivnik(P1)] for p in self.granice[P1])

    # vraca sortiran set dozvoljenih boja koje mogu da se igraju
    def dozvoljeni_potezi(self, igrac=None):
        if igrac is None:
            igrac = self.na_potezu
        return sorted({self.tabla[r][c].boja for r, c in self.granice[igrac]})

    def je_dozvoljen(self, boja, igrac=None):
        return boja in self.dozvoljeni_potezi(igrac)

    # proverava da li je region nekog igraca prazan, ako jeste taj igrac je automatski izgubio
    def kraj_igre(self):
        if not self.regioni[P1] or not self.regioni[P2]:
            return True
        return not self.dozvoljeni_potezi(self.na_potezu)

    def pobednik(self):
        if not self.regioni[P1]:
            return P2
        if not self.regioni[P2]:
            return P1
        if not self.dozvoljeni_potezi(self.na_potezu):
            # racuna ko ima veci region ako nema neki igrac dozvoljeni potez
            # ovo ne vidim kad bi u praksi zapravo bilo ali pise u zadatku
            a, b = len(self.regioni[P1]), len(self.regioni[P2])
            if a == b:
                return None
            return P1 if a > b else P2
        return None

    def odigraj(self, boja):
        igrac = self.na_potezu
        if not self.je_dozvoljen(boja, igrac):
            raise ValueError(f"Boja {boja} nije dozvoljen potez za P{igrac}.")

        nova_tabla = [[Polje(p.boja, p.vlasnik) for p in red] for red in self.tabla]

        za_obradu = list(self.regioni[igrac])
        for r, c in za_obradu:
            nova_tabla[r][c].boja = boja

        while za_obradu:
            r, c = za_obradu.pop()
            for nr, nc in self.susedi(r, c):
                sused = nova_tabla[nr][nc]
                if sused.vlasnik != igrac and sused.boja == boja:
                    sused.vlasnik = igrac
                    za_obradu.append((nr, nc))

        return Stanje(self.n, self.k, nova_tabla, protivnik(igrac))















