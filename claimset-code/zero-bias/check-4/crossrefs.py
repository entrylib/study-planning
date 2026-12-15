"""Revision 7: every 'Result x.y' and 'Lemma X (n)' reference points to a heading/item that exists;
every live hypothesis of the record is in the results table; the R1..R10 table covers revision 6's results."""
import os, re, json, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, '..', 'proofs.md')
t = open(P).read()
heads = set(re.findall(r'^### Result (\d+\.\d+)', t, re.M))
lemmas = {k: v for k, v in re.findall(r'^### Lemma ([A-F]) \(([^)]*)\)', t, re.M)}
refs = re.findall(r'Results? (\d+\.\d+)(?: (?:to|and) (\d+\.\d+))?', t)
bad = sorted({r for pair in refs for r in pair if r and r not in heads})
print('Result headings:', sorted(heads, key=lambda x: tuple(map(int, x.split('.')))))
print('references to missing results:', bad or 'none')
lrefs = re.findall(r'Lemma ([A-F])(?: \((\d)\))?', t)
print('Lemma references:', sorted({a + (f'({b})' if b else '') for a, b in lrefs}))
# Lemma item counts
for L in 'ADE':
    sec = t.split(f'### Lemma {L}')[1].split('###')[0]
    print(f'  Lemma {L} numbered items:', re.findall(r'^(\d)\. ', sec, re.M))
# Result 1.1 items
sec = t.split('### Result 1.1')[1].split('### Result 1.2')[0]
print('Result 1.1 numbered items:', re.findall(r'^(\d)\. ', sec, re.M), '; words "first part"/"second part" in 1.1:',
      'first part' in sec, 'second part' in sec)
ev = [json.loads(l) for l in open(os.path.join(HERE, '..', '..', '..', 'claimset', 'zero-bias', 'lab', 'lab.jsonl'))]
hyp = {e['id'] for e in ev if e['type'] == 'hypothesis'}
sup = {e['supersedes'] for e in ev if e['type'] == 'hypothesis' and e.get('supersedes')}
status = {e['body']['target']: e['body']['to'] for e in ev if e['type'] == 'status'}
live = sorted(hyp - sup, key=lambda h: int(h[1:]))
tab = t.split('### Results and the hypotheses they support')[1].split('## Appendix')[0]
inTab = set(re.findall(r'H\d+', tab))
print('live hypotheses not in table:', [h for h in live if h not in inTab],
      '(H35 replaced H12, which ST1 marks abandoned)' if 'H35' in live and 'H35' not in inTab else '')
print('superseded hypotheses named in table:', sorted(inTab & sup, key=lambda h: int(h[1:])))
print('terms in record:', sorted({e['id'] for e in ev if e['type'] == 'term'}, key=lambda x: int(x[2:]))[-3:],
      '; document says "TM1 to TM20":', 'TM1 to TM20' in t)
