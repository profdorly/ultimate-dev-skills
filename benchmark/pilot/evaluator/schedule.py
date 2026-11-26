#!/usr/bin/env python3
import argparse, json, random
p = argparse.ArgumentParser()
p.add_argument('--seed', type=int, required=True)
p.add_argument('--pairs', type=int, default=3)
a = p.parse_args()
if a.pairs < 1: p.error('--pairs must be positive')
rng = random.Random(a.seed)
blocks = [(task, pair) for task in ('debugging', 'database-migrations') for pair in range(1, a.pairs + 1)]
rng.shuffle(blocks)
runs = []
for task, pair in blocks:
    conditions = ['skill', 'control']
    rng.shuffle(conditions)
    runs += [{'task': task, 'pair': pair, 'condition': c} for c in conditions]
print(json.dumps({'seed': a.seed, 'runs': runs}, indent=2))
