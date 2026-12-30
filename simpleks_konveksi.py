from fractions import Fraction as F

PRODUK = ["Kemeja", "Kaos"]
LABA = [25385, 15000]               
BATASAN = [("Unione (meter)",        [1.6, 0], 960),
           ("Cotton Combed (kg)",    [0, 0.3], 300),
           ("Waktu kerja (menit)",   [20, 12], 21600)]

def tampil(T, basis, nama_kol, judul):
    print(f"\n{judul}")
    print(f"{'Basis':<7}" + "".join(f"{n:>14}" for n in nama_kol) + f"{'RHS':>17}")
    for i, row in enumerate(T):
        nm = "Z" if i == len(T) - 1 else basis[i]
        print(f"{nm:<7}" + "".join(f"{float(v):>14,.4f}" for v in row[:-1]) + f"{float(row[-1]):>17,.2f}")

def simpleks(laba, batasan):
    n, m = len(laba), len(batasan)
    kol = [f"x{j+1}" for j in range(n)] + [f"s{i+1}" for i in range(m)]
    T = []
    for i, (_, a, b) in enumerate(batasan):
        T.append([F(str(v)) for v in a] + [F(int(i == k)) for k in range(m)] + [F(str(b))])
    T.append([-F(str(c)) for c in laba] + [F(0)] * m + [F(0)])
    basis = [f"s{i+1}" for i in range(m)]
    tampil(T, basis, kol, "Tabel Awal")
    it = 0
    while min(T[-1][:-1]) < 0:                      
        it += 1
        k = T[-1][:-1].index(min(T[-1][:-1]))     
        rasio = [(T[i][-1] / T[i][k], i) for i in range(m) if T[i][k] > 0]
        if not rasio:
            raise ValueError("Solusi tidak terbatas (unbounded)")
        _, r = min(rasio)                         
        print(f"\nIterasi {it}: kolom kunci {kol[k]}, baris kunci {basis[r]}, "
              f"elemen pivot {float(T[r][k]):.2f}")
        T[r] = [v / T[r][k] for v in T[r]]
        for i in range(len(T)):
            if i != r:
                f = T[i][k]
                T[i] = [a - f * b for a, b in zip(T[i], T[r])]
        basis[r] = kol[k]
        tampil(T, basis, kol, f"Tabel Iterasi {it}")
    return T, basis, kol

if __name__ == "__main__":
    T, basis, kol = simpleks(LABA, BATASAN)
    print("\n=== HASIL OPTIMAL ===")
    for j, p in enumerate(PRODUK):
        x = next((T[i][-1] for i, b in enumerate(basis) if b == f"x{j+1}"), F(0))
        print(f"Produksi {p:<8}: {float(x):.0f} pcs/minggu")
    print(f"Keuntungan maksimum : Rp {float(T[-1][-1]):,.0f} per minggu")
    for i, (nama, _, _) in enumerate(BATASAN):
        print(f"Harga bayangan {nama:<22}: Rp {float(T[-1][len(LABA)+i]):,.1f} per satuan")
    try:                                              
        from scipy.optimize import linprog
        res = linprog([-c for c in LABA], A_ub=[a for _, a, _ in BATASAN],
                      b_ub=[b for _, _, b in BATASAN], method="highs")
        print(f"\nVerifikasi SciPy    : x = {res.x.round(2)}, Z = Rp {-res.fun:,.0f}")
    except ImportError:
        print("\n(SciPy tidak terpasang, verifikasi dilewati)")