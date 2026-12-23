"""Print the two single-edit failures from the archived observations."""
import csv, json
from pathlib import Path
data = Path(__file__).resolve().parent / 'data'
def rows(file):
    with (data / file).open(encoding='utf8', newline='') as stream:
        yield from csv.DictReader(stream)
focal = [r for r in rows('ledger.csv') if (r['task'], r['version'], r['arm']) == ('153','old','P')]
dispatch = [r for r in rows('branch.csv') if r['arm']=='B' and r['edit']=='add']
assert len(focal)==len(dispatch)==2
for r in focal:
    assert r['valid']=='True' and r['score']=='0'
    assert int(r['F'])+int(r['P'])==45 and not json.loads(r['missing_P']) and not json.loads(r['extra'])
for r in dispatch:
    assert r['score']=='0' and r['passes']=='44' and not json.loads(r['extra'])
misses=[]
for name, records, key in [('Exception fix',focal,'missing_F'),('Class dispatch',dispatch,'missing')]:
    tests={tuple(json.loads(r[key])) for r in records}
    assert len(tests)==1
    test, = tests.pop()
    misses.append(test)
    print(f'{name}: 44/45, score 0. Missing {test}')
assert misses[0]!=misses[1]
for r in rows('summary.csv'):
    if r['task']=='cloudpipe__cloudpickle-153':
        print(r['version'], 'focal score', r['P'], 'both edits',r['PQ'],'focal on parent',r['HP'])
