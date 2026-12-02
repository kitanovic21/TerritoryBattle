from dataclasses import dataclass
import random

#vlasnik polja
NEUTRALNO = 0
P1 = 1
P2 = 2

#paleta boja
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
        self.n = n                  # dimenzija table (n x n)
        self.k = k                  # broj boja
        self.tabla = tabla          # matrica n x n objekata Polje
        self.na_potezu = na_potezu  # P1 ili P2

    @staticmethod
    def pocetno(n,k, prvi=P1):
        if not(2 <= n <= 30 and 2<= k <= 15):
            raise ValueError("n must be between 2 and 30,k must be between 2 and 15")

        tabla = [[Polje(random.randrange(k)) for _ in range(n)] for _ in range(n)]
        tabla[0][0].vlasnik = P1
        tabla[n-1][n-1].vlasnik = P2

        while tabla[n - 1][n - 1].boja == tabla[0][0].boja:
            tabla[n - 1][n - 1].boja = random.randrange(k)

        return Stanje(n, k, tabla, prvi)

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
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:   # gore, dole, levo, desno
            nr = r + dr
            nc = c + dc
            if 0 <= nr < self.n and 0 <= nc < self.n:       # da ne izađemo van table
                rezultat.append((nr, nc))
        return rezultat

    def region(self, igrac):
        polja = []
        for r in range(self.n):
            for c in range(self.n):
                if self.tabla[r][c].vlasnik == igrac:
                    polja.append((r, c))
        return polja


