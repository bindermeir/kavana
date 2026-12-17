"""Split the full candidate table: candidates.tsv keeps shift 0 (the main result);
data/candidates_all_shifts.tsv keeps every Delta-T shift; candidates_exclusive.tsv = exclusive rows, all shifts."""
import shutil
shutil.move('candidates.tsv', 'data/candidates_all_shifts.tsv')
L = open('data/candidates_all_shifts.tsv').read().splitlines()
h = L[0]; cols = h.split('\t'); si = cols.index('shift'); ci = cols.index('conv')
open('candidates.tsv', 'w').write('\n'.join([h] + [l for l in L[1:] if l.split('\t')[si] == '0']) + '\n')
open('candidates_exclusive.tsv', 'w').write('\n'.join([h] + [l for l in L[1:] if l.split('\t')[ci] == 'exclusive']) + '\n')
