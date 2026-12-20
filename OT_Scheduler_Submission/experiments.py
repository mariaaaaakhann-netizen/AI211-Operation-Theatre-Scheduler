import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from solver import solve,check,MODES

def run():
    rng = np.random.default_rng(211)
    rows = []
    for case in range(30):
        tight=case>=15
        rooms={'A':3,'B':5} if tight else {'A':3,'B':4,'C':5,'D':6,'E':8}
        slots=list(range(4 if tight else 6))
        surgeries={f'S{i}':(f'D{rng.integers(0, 3 if tight else 5)}',int(rng.integers(2, 6 if tight else 9))) for i in range(8)}
        outcomes=[]
        for mode in MODES:
            sol,stats=solve(surgeries,rooms,slots,mode)
            assert all(not check(surgeries,rooms,slots,x) for x in sol)
            outcomes.append(bool(sol)); rows.append(dict(case=case,scenario='tight' if tight else 'normal',mode=mode,solved=bool(sol),**stats))
        assert len(set(outcomes))==1
    return rows
if __name__=='__main__':
    rows=run()
    df = pd.DataFrame(rows)
    df.to_csv('results.csv', index=False)
    averages = df.groupby('mode')[['nodes', 'backtracks', 'ms']].mean().reindex(MODES)
    print(averages)
    plt.style.use('dark_background')
    for column in ['nodes', 'backtracks', 'ms']:
        plt.figure(figsize=(9, 5))
        plt.bar(averages.index, averages[column])
        plt.ylabel('Average ' + column)
        plt.title('Algorithm comparison: ' + column)
        plt.xticks(rotation=15)
        plt.tight_layout()
        plt.savefig('average_' + column + '.png')
        plt.close()
