"""O ΔF pelas unidades pareadas (Gorassini et al., 2002), só com a biblioteca padrão (#96).

É a referência da campanha para a função `delta_f` do pyremoto (que usa numpy): as duas seguem a
mesma receita, passo a passo, e o teste do pyremoto confere os números deste script nos mesmos
trens sintéticos. Também mede as corridas do ReMoto nesta máquina, que não tem numpy.

Os critérios padrão são os de Orssatto et al. (2021, GeroScience 43:2719, Métodos), os mais
próximos publicados do protocolo do OSF 3maut (TA, triângulo de 10 s de subida e 10 s de descida
até 20% do torque máximo), cujos Métodos não foram lidos:

- a taxa instantânea de cada unidade (1000/ISI, no instante do segundo disparo do intervalo) é
  ajustada por um polinômio de 5ª ordem no tempo, do primeiro ao último disparo ("poly5"); a média
  ponderada por uma janela de Hanning de `janela_ms` ("hanning") fica como alternativa;
- só entram unidades com pelo menos `min_disparos` = 10 disparos;
- o teste é recrutado pelo menos `min_rec_ms` = 1000 ms depois do controle, e o controle é
  desrecrutado depois do teste (ou junto);
- r ≥ `min_r` = 0,7 entre as taxas suavizadas dos dois, enquanto o teste dispara;
- o controle não satura: a maior taxa dele enquanto o teste dispara menos a taxa dele no
  recrutamento do teste passa de `min_modulacao_hz` = 0,5 Hz.

Enquanto o teste dispara quer dizer nos pontos P: o primeiro disparo do teste, os múltiplos de
`passo_ms` entre o primeiro e o último, e o último. ΔF do par = taxa suavizada do controle no
primeiro disparo do teste − no último. O ΔF da unidade de teste é a média dos pares válidos.

    python -I delta_f.py --teste      confere o método em pares sintéticos de ΔF conhecido
"""

import math
import statistics

GRAU = 5


def _resolver(a, b):
    """Eliminação de Gauss com pivô parcial; a é n×n, b tem n."""
    n = len(b)
    m = [list(a[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda i: abs(m[i][c]))
        m[c], m[p] = m[p], m[c]
        if m[c][c] == 0:
            raise ValueError("sistema singular")
        for i in range(c + 1, n):
            f = m[i][c] / m[c][c]
            for j in range(c, n + 1):
                m[i][j] -= f * m[c][j]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (m[i][n] - sum(m[i][j] * x[j] for j in range(i + 1, n))) / m[i][i]
    return x


class Suave:
    """A taxa suavizada de uma unidade (Hz), que se avalia entre o primeiro e o último disparo."""

    def __init__(self, disparos_ms, metodo="poly5", janela_ms=2000.0):
        d = sorted(set(disparos_ms))  # um disparo repetido daria um intervalo zero
        self.inicio, self.fim = d[0], d[-1]
        self.t = d[1:]
        self.f = [1000.0 / (b - a) for a, b in zip(d, d[1:])]
        self.metodo = metodo
        self.meia = janela_ms / 2
        if metodo == "poly5":
            # o tempo levado a [-1, 1], para o sistema normal ficar bem condicionado
            self.c0 = (self.inicio + self.fim) / 2
            self.c1 = (self.fim - self.inicio) / 2
            x = [(t - self.c0) / self.c1 for t in self.t]
            k = GRAU + 1
            a = [[sum(xi ** (i + j) for xi in x) for j in range(k)] for i in range(k)]
            b = [sum(fi * xi ** i for xi, fi in zip(x, self.f)) for i in range(k)]
            self.coef = _resolver(a, b)
        elif metodo != "hanning":
            raise ValueError(metodo)

    def __call__(self, t):
        if self.metodo == "poly5":
            x = (t - self.c0) / self.c1
            return sum(c * x ** i for i, c in enumerate(self.coef))
        soma = peso = 0.0
        for ti, fi in zip(self.t, self.f):
            if abs(ti - t) < self.meia:
                w = 0.5 * (1 + math.cos(math.pi * (ti - t) / self.meia))
                soma += w * fi
                peso += w
        return soma / peso if peso > 0 else float("nan")


def pontos(inicio, fim, passo_ms):
    """O primeiro disparo, os múltiplos de passo_ms estritamente entre o primeiro e o último, e o
    último."""
    k0 = math.floor(inicio / passo_ms) + 1
    k1 = math.ceil(fim / passo_ms) - 1
    return [inicio] + [k * passo_ms for k in range(k0, k1 + 1)] + [fim]


def _r(xs, ys):
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx == 0 or syy == 0:
        return 0.0
    return sxy / math.sqrt(sxx * syy)


def delta_f(unidades, metodo="poly5", janela_ms=2000.0, passo_ms=10.0, min_disparos=10, min_rec_ms=1000.0,
            min_r=0.7, min_modulacao_hz=0.5):
    """unidades: listas de instantes de disparo (ms), uma por unidade. Devolve uma lista com um
    dicionário por unidade de teste com pelo menos um par válido: indice, delta_f (Hz) e pares,
    uma lista de (controle, ΔF do par, r)."""
    suaves = [Suave(u, metodo, janela_ms) if len(u) >= min_disparos else None for u in unidades]
    saida = []
    for it, st in enumerate(suaves):
        if st is None:
            continue
        p = pontos(st.inicio, st.fim, passo_ms)
        ft = [st(t) for t in p]
        pares = []
        for ic, sc in enumerate(suaves):
            if ic == it or sc is None:
                continue
            if st.inicio - sc.inicio < min_rec_ms or sc.fim < st.fim:
                continue
            fc = [sc(t) for t in p]
            r = _r(fc, ft)
            if not r >= min_r:
                continue
            if not max(fc) - fc[0] > min_modulacao_hz:
                continue
            pares.append((ic, fc[0] - fc[-1], r))
        if pares:
            saida.append({"indice": it, "delta_f": statistics.fmean(q[1] for q in pares), "pares": pares})
    return saida


def trem(taxa_hz, t0_ms, t1_ms, passo_ms=0.5):
    """Disparos (ms) de um oscilador integra-e-dispara com taxa_hz(t_ms), de t0_ms a t1_ms. Com o
    passo de 0,5 ms e t0_ms inteiro, os instantes são exatos em ponto flutuante."""
    fase, t, out = 0.0, t0_ms, []
    while t < t1_ms:
        fase += taxa_hz(t) * passo_ms / 1000.0
        if fase >= 1.0:
            out.append(t)
            fase -= 1.0
        t += passo_ms
    return out


# o par sintético: um triângulo de 10 s de subida e 10 s de descida; o controle acompanha a entrada
# (8 a 20 Hz); o teste dispara a 6 Hz mais 10 Hz por unidade de entrada acima de 0,2
def entrada(t_ms):
    t = t_ms / 1000.0
    return t / 10 if t <= 10 else max(0.0, (20 - t) / 10)


def controle(t_ms):
    return 8 + 12 * entrada(t_ms)


def teste(t_ms):
    return 6 + 10 * max(0.0, entrada(t_ms) - 0.2)


def _teste():
    u_ctl = trem(controle, 0, 19900)
    # o teste recrutado com a entrada em 0,4 (4 s) e desrecrutado em 0,2 (18 s): ΔF = 12 × 0,2 = 2,4 Hz;
    # recrutado e desrecrutado no mesmo nível (4 s e 16 s): ΔF = 0
    casos = {"histerese": trem(teste, 4000, 18000), "sem_histerese": trem(teste, 4000, 16000)}
    for metodo in ("poly5", "hanning"):
        for nome, u in casos.items():
            r = delta_f([u_ctl, u], metodo=metodo)
            assert len(r) == 1 and r[0]["indice"] == 1 and len(r[0]["pares"]) == 1, r
            print(f"{metodo} {nome}: ΔF {r[0]['delta_f']:.9f} Hz, r {r[0]['pares'][0][2]:.9f}, "
                  f"{len(u)} disparos do teste, {len(u_ctl)} do controle")
            esperado = 2.4 if nome == "histerese" else 0.0
            assert abs(r[0]["delta_f"] - esperado) < 0.4
    # recrutamento a menos de 1 s do controle: par recusado
    assert delta_f([u_ctl, trem(teste, 500, 18000)]) == []
    # controle saturado (taxa constante depois de 3 s): par recusado
    u_sat = trem(lambda t: min(controle(t), controle(3000)), 0, 19900)
    assert delta_f([u_sat, casos["histerese"]]) == []
    # o controle parando antes do teste: par recusado
    assert delta_f([trem(controle, 0, 17000), casos["histerese"]]) == []
    print("ok")


if __name__ == "__main__":
    import sys
    if "--teste" in sys.argv:
        _teste()
    else:
        print(__doc__)
