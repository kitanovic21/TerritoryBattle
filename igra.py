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

    def kraj_igre(self):
        teritorija1 = len(self.region(P1))
        teritorija2 = len(self.region(P2))

        if teritorija1 == 0:
            return True, P2
        elif teritorija2 == 0:
            return True, P1

        if not self.dozvoljeni_potezi():
            if teritorija1 > teritorija2:
                return True, P1
            elif teritorija2 > teritorija1:
                return True, P2
            else:
                return True, 0  # nerešeno

        return False, None

    def odigraj(self,boja):
        igrac = self.na_potezu

        nova_tabla = []
        for red in self.tabla:
            novi_red=[]
            for polje in red:
                novi_red.append(Polje(polje.boja, polje.vlasnik))
            nova_tabla.append(novi_red)

        novo = Stanje(self.n, self.k, nova_tabla, protivnik(igrac))

        za_obradu = self.region(igrac)
        for r,c in za_obradu:
            nova_tabla[r][c].boja = boja

        while za_obradu:
            r,c = za_obradu.pop()
            for nr,nc in novo.susedi(r,c):
                sused = nova_tabla[nr][nc]
                if sused.vlasnik != igrac and sused.boja == boja:
                    sused.vlasnik = igrac
                    za_obradu.append((nr,nc))

        return novo















