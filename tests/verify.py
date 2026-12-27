"""Own version of the return policy, written apart from the workflow. Compares result and refund of every random request."""
import json, collections
D = json.load(open('rand.json')); n = bad = 0; seen = collections.Counter(); worst = 0
for d in D:
    S, L = d['set'], d['lines']; taken = collections.Counter(); exp = []
    for c in d['cases']:
        l = L[int(c['line'][1:]) - 1]; own = c['reason'] in ('changed_mind', 'size'); q = 1 if l['qty'] == 1 else c['qty']; share = l['off'] / l['sum'] if l['sum'] else 0
        def go():
            if d['from'][c['msg'] - 1] != l['ph'] or l['days'] is None: return 'person', 0
            if l['ret']: return 'no', 0
            if own and (l['cat'] == S['never'] or l['days'] > S['window'] or c['condition'] == 'used' or (l['cat'] == S['sealed'] and c['condition'] == 'unused')): return 'no', 0
            fault = c['reason'] not in ('changed_mind', 'size', 'unknown')
            if fault and l['days'] > (S['defect_days'] if c['reason'] == 'not_working' else S['fault_days']): return 'person', 0
            if c['reason'] == 'unknown' or c['wish'] == 'unknown' or q == 0 or (own and c['condition'] == 'unknown') or (fault and not c['photo']): return 'ask', 0
            taken[c['line']] += q
            if taken[c['line']] > l['qty']: return 'person', 0
            money = l['price'] * q * (1 - share) if c['wish'] == 'refund' else 0
            if c['reason'] == 'missing' and c['wish'] == 'refund': return 'person', 0
            if (c['wish'] == 'repair' and c['reason'] != 'not_working') or (c['reason'] in ('damaged', 'wrong_item') and c['condition'] == 'used'): return 'person', money
            return 'eligible', money
        exp.append([*go(), l, c, q, own])
    for o in {l['order'] for l in L}:
        E = [e for e in exp if e[0] == 'eligible' and e[1] > 0 and e[2]['order'] == o]
        if not E: continue
        whole = all(not e[5] for e in E) and all(not l['ret'] and sum(e[4] for e in E if e[2] is l) == l['qty'] for l in L if l['order'] == o)
        if whole: E[-1][1] += E[-1][2]['fee']
        T = sum(e[1] for e in E)
        for e in E:
            e.append(T)
            if T > S['limit'] + 1.5: e[0] = 'person'
            elif T > S['limit'] - 1.5: e.append('edge')
    for e, r in zip(exp, d['res']):
        n += 1; seen[r[0]] += 1; diff = abs(e[1] - r[1]); worst = max(worst, diff)
        if (e[0] != r[0] and e[-1] != 'edge') or diff > 3: bad += 1; print('DIFF', e[0], round(e[1], 2), r, e[3])
print(len(D), 'inboxes', n, 'requests', dict(seen), 'different:', bad, 'largest rounding difference Tk', round(worst, 2))
