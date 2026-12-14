# -*- coding: utf-8 -*-
"""Builds the scenarios of invariant 10 (conduction block) from the three aidp-force-task scenarios.

Primary source: Oliveira (2021, dissertation) and Cardoso de Oliveira, Watanabe and Kohn (2022, J
Neural Eng 19 056022). Three scenarios: S0 control; S1 demyelination without block (reduced
conduction velocities); S2 demyelination with conduction block of 65% of the motor axons, those of
lowest index. The three public scenarios already encode this, and this script does NOT touch that
part.

Two protocols, both from the dissertation, section 3.5 and chapter 4:

  cvm   the MVC (maximum voluntary contraction), which is what the public scenarios already are:
        2 s of rest at 40 Hz (ISI 25 ms), then 250 Hz (ISI 4 ms), gamma order 1. Claim of the
        article: the mean MVC torque drops in S2 and stays the same in S1, because demyelination
        alone does not weaken the muscle -- only the block does.
  dez   the force task at 10% MVC, which is NOT among the 45 public scenarios: the same rest, then
        ISI 13.0 ms (S0, S1) or 7.2 ms (S2, which needs more drive for the same torque), gamma
        order 7. Claim: torque CV 1.67% in the control, about the same in S1, and about double in
        S2 (3.2 to 3.5%).

THE ADJUSTMENT THAT THE PUBLIC SCENARIOS DO NOT HAVE. The dissertation (p. 61) says that the force
task needed TWO adjustments, in the same paragraph: maximum Ia->MN conductance of 0.1 uS, "given
that the synaptic gain in force tasks is smaller than in position tasks" (our translation), and
dynamic and static fusimotor drive at 25 Hz. The three aidp-force-task scenarios have the fusimotor
drive at 25 Hz (the position ones, 50 and 48), but Ia->MN at 600 nS, which is the value of the
position scenarios. This script sets the 100 nS of the protocol -- and says so in the scenario
name, so that there is no confusion with the public ones.

    python -I monta10.py <folder> <seed>...          cvm and dez of S0..S2 for each seed
    python -I monta10.py <folder> dez <seed>...      only the 10% task (and the same for cvm)
    python -I monta10.py <folder> pos <seed>...      the position task, from aidp-position-task

The public scenarios come from a checkout of the public ReMoto repository, given by the
environment variable REMOTO_RAIZ.
"""
import json
import os
import sys

# In the campaign runs the script used fixed paths into a checkout of the public repository:
# BASE = '<remoto checkout>/scenarios/aidp-force-task-%s.json' and
# BASE_POS = '<remoto checkout>/scenarios/aidp-position-task-%s.json'.
RAIZ = os.environ.get('REMOTO_RAIZ') or ''
BASE = os.path.join(RAIZ, 'scenarios', 'aidp-force-task-%s.json')
GMAX_IA_MN = 100                 # nS, the 0.1 uS of the dissertation
ISI_DEZ = {'s0': 13.0, 's1': 13.0, 's2': 7.2}
ORDEM_DEZ = 7

# The position task, which only the 2022 article describes (section 2.1.5): ISI 13.8 ms in S0 and
# S1 and 7.6 ms in S2, order 7. The three public aidp-position-task scenarios have 13.8 ms also in
# S2, faithful to the published PositionTask.f90 and not to the article. Ia->MN is the value of the
# program with which the article was run, 0.30 uS in the 30 pairs of confPositionTask_S*.rmto; the
# public scenarios have 600 nS.
BASE_POS = os.path.join(RAIZ, 'scenarios', 'aidp-position-task-%s.json')
GMAX_IA_MN_POS = 300
ISI_POS = {'s0': 13.8, 's1': 13.8, 's2': 7.6}
ORDEM_POS = 7


def le_publico(caminho):
    """Reads a public scenario, or stops with a message that says what is missing."""
    if not os.path.isfile(caminho):
        raise SystemExit('public scenario not found: %r\nSet REMOTO_RAIZ to the path of a '
                         'checkout of the public ReMoto repository.' % caminho)
    with open(caminho, encoding='utf-8') as fh:
        return json.load(fh)


def achata(o, pref=''):
    fora = {}
    if isinstance(o, dict):
        for k, v in o.items():
            fora.update(achata(v, pref + '/' + k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            fora.update(achata(v, pref + '[%d]' % i))
    else:
        fora[pref] = o
    return fora


def monta(saida, cenario, protocolo, semente):
    base = le_publico((BASE_POS if protocolo == 'pos' else BASE) % cenario)
    d = json.loads(json.dumps(base))
    st = d['legacy']['settings']
    gmax = GMAX_IA_MN_POS if protocolo == 'pos' else GMAX_IA_MN

    if protocolo == 'pos':
        taxa = 1000.0 / ISI_POS[cenario]
        st['tractSeries'] = {'DT:CM_ext': [[0.0, 40.0], [2000.0, 40.0], [2000.0, taxa],
                                           [12000.0, taxa]]}
        st['tractStd'] = {'DT:CM_ext': ORDEM_POS}
        rot = 'tarefa de posicao, ISI %.1f ms, ordem %d' % (ISI_POS[cenario], ORDEM_POS)
    elif protocolo == 'dez':
        taxa = 1000.0 / ISI_DEZ[cenario]
        st['tractSeries'] = {'DT:CM_ext': [[0.0, 40.0], [2000.0, 40.0], [2000.0, taxa],
                                           [12000.0, taxa]]}
        st['tractStd'] = {'DT:CM_ext': ORDEM_DEZ}
        rot = '10%% da CVM, ISI %.1f ms, ordem %d' % (ISI_DEZ[cenario], ORDEM_DEZ)
    elif protocolo == 'cvm':
        rot = 'CVM, ISI 4 ms, ordem 1'
    else:
        raise SystemExit('unknown protocol: %s' % protocolo)

    for r in d['legacy']['tables']['CONDUCTANCE_TYPE']['rows']:
        if str(r[0]).startswith('AF Ia-MN'):
            r[4] = gmax

    d['seed'] = semente
    d['name'] = 'invariante 10, %s, %s, Ia->MN %d nS' % (cenario.upper(), rot, gmax)
    if protocolo == 'pos':
        d['description'] = ('Derivado de aidp-position-task-%s com o protocolo de Cardoso de '
                            'Oliveira, Watanabe e Kohn (2022): %s, condutancia Ia->MN de 0,30 uS '
                            'como no ReMoto_AIDP.' % (cenario, rot))
    else:
        d['description'] = ('Derivado de aidp-force-task-%s com o protocolo da dissertacao de '
                            'Oliveira (2021): %s, condutancia Ia->MN de 0,1 uS.' % (cenario, rot))
    json.dump(d, open(saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    # proof by difference: only what this script declares may change
    a, b = achata(base), achata(json.load(open(saida, encoding='utf-8')))
    dif = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    permitido = ('/name', '/description', '/seed', '/legacy/settings/tractSeries',
                 '/legacy/settings/tractStd', '/legacy/tables/CONDUCTANCE_TYPE/rows')
    estranho = [k for k in dif if not k.startswith(permitido)]
    ia = [k for k in dif if k.startswith('/legacy/tables/CONDUCTANCE_TYPE/rows')]
    for k in ia:
        linha = int(k.split('rows[')[1].split(']')[0])
        if not str(base['legacy']['tables']['CONDUCTANCE_TYPE']['rows'][linha][0]).startswith(
                'AF Ia-MN') or not k.endswith('[4]'):
            estranho.append(k)
    if estranho:
        raise SystemExit('%s changed more than declared: %s' % (saida, estranho))
    return len(dif), len(ia)


if __name__ == '__main__':
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    destino = sys.argv[1]
    os.makedirs(destino, exist_ok=True)
    args = sys.argv[2:]
    protocolos = ('cvm', 'dez')
    if args and args[0] in ('cvm', 'dez', 'pos'):
        protocolos = (args[0],)
        args = args[1:]
    for semente in [int(x) for x in args]:
        for protocolo in protocolos:
            for cenario in ('s0', 's1', 's2'):
                nome = os.path.join(destino, '%s-%s-sem%d.json' % (protocolo, cenario, semente))
                n, ia = monta(nome, cenario, protocolo, semente)
                print('%s  %d fields changed (%d Ia->MN conductances), nothing beyond what is '
                      'declared' % (os.path.basename(nome), n, ia))
