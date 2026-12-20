"""Check the Usage Ledger contracts and compiled paths."""
from pathlib import Path
import z3 as z
from mir import MAX, interpret
from source import evaluate

args = z.Ints('stream last total sealed source seq reading finish')
stream, last, total, sealed, source, seq, reading, finish = args
domain = z.And(*[z.And(0 <= v, v <= MAX) for v in args])


def same(xs, ys):
    return z.And(*[x == y for x, y in zip(xs, ys, strict=True)])


valid = z.And(stream > 0, source == stream, sealed == 0, seq > last,
              reading >= total, z.Or(finish == 0, finish == 1))
recorded, prior = z.Ints('recorded prior')


def properties(out):
    high, value, closed, delta, ok = out
    return {
        'admission': (ok == 1) == valid,
        'commit': z.Implies(valid, same(out, (seq, reading, finish, reading-total, 1))),
        'rejection': z.Implies(z.Not(valid), same(out, (last, total, sealed, 0, 0))),
        'finality': z.Implies(sealed > 0, z.And(closed == sealed, delta == 0, ok == 0)),
        'replay': z.Implies(prior <= last, z.And(prior <= high,
                             z.Implies(seq <= prior, z.And(ok == 0, delta == 0)))),
        'history_step': z.Implies(recorded == total, recorded + delta == value),
        'monotone': z.And(high >= last, value >= total),
    }


def obligations():
    direct, unsafe = evaluate(Path('usage/src/lib.rt').read_text(), args, 5)
    paths, risk = interpret('usage', args, 5)
    cases = {'source_contracts': [unsafe], 'missing_return_or_overflow': [risk]}
    groups = {}
    for path, output in paths:
        groups.setdefault(output, []).append(path)
    for output, conditions in groups.items():
        path = z.Or(*conditions)
        claims = properties(output)
        claims['source_equals_mir'] = same(output, direct)
        for key, claim in claims.items():
            cases.setdefault(key, []).append(z.And(path, z.Not(claim)))
    return {key: z.And(domain, z.Or(*bad)) for key, bad in cases.items()}


if __name__ == '__main__':
    for name, formula in obligations().items():
        solver = z.Solver()
        solver.set(timeout=30000)
        solver.add(formula)
        Path('build', name + '.smt2').write_text(solver.to_smt2())
        answer = solver.check()
        if answer != z.unsat:
            raise SystemExit(f'{name}: {solver.model() if answer == z.sat else solver.reason_unknown()}')
        print(name, 'UNSAT')
