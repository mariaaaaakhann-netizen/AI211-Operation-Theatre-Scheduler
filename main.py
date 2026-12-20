import pandas as pd
from solver import solve, check, repair, MODES

def load_data(folder):
    a = pd.read_csv(folder + '/surgeries.csv', dtype=str)
    b = pd.read_csv(folder + '/theatres.csv', dtype=str)
    c = pd.read_csv(folder + '/slots.csv', dtype=str)
    surgeries = {}
    rooms = {}
    for row in a.itertuples():
        surgeries[row.surgery] = (row.surgeon, int(row.team_size))
    for row in b.itertuples():
        rooms[row.theatre] = int(row.capacity)
    slots = c.slot.tolist()
    if any(f.isna().any().any() for f in [a,b,c]) or len(surgeries)!=len(a) or len(rooms)!=len(b) or len(set(slots))!=len(slots) or not surgeries or not rooms or not slots or any(v[1]<=0 for v in surgeries.values()) or any(v<=0 for v in rooms.values()):
        raise ValueError('Invalid input data')
    return surgeries, rooms, slots

def show(schedule, surgeries, rooms, slots):
    grid = pd.DataFrame('-', index=slots, columns=list(rooms))
    for s in schedule:
        r,t = schedule[s]
        grid.loc[t,r] = s + '/' + surgeries[s][0]
    print(grid.to_string())
    print('Conflicts:', check(surgeries, rooms, slots, schedule) or 'None')

def main():
    surgeries, rooms, slots = load_data('data')
    locks = {}
    schedule = None
    while True:
        print('\nOPERATION THEATRE SCHEDULER\n1. View data\n2. Generate schedule\n3. Multiple schedules\n4. Lock surgery\n5. Clear locks\n6. Repair schedule\n7. Check schedule conflicts\n8. Compare algorithms\n0. Exit')
        choice = input('Choice: ').strip()
        try:
            if choice == '0':
                break
            elif choice == '1':
                print(surgeries, rooms, slots, 'Locks:', locks, sep='\n')
            elif choice in ['2','3']:
                for i, mode in enumerate(MODES, 1):
                    print(i, mode)
                n = int(input('Algorithm: '))
                if n not in range(1,5):
                    raise ValueError('Choose 1-4')
                limit = int(input('Number of schedules (1-10): ')) if choice == '3' else 1
                if limit not in range(1,11):
                    raise ValueError('Choose 1-10')
                solutions, stats = solve(surgeries, rooms, slots, MODES[n-1], locks, limit)
                print(stats)
                schedule = None
                if not solutions:
                    print('No valid schedule exists.')
                else:
                    for i, solution in enumerate(solutions,1):
                        print('Schedule', i)
                        show(solution, surgeries, rooms, slots)
                    n = int(input('Select schedule: ')) if len(solutions)>1 else 1
                    if n not in range(1,len(solutions)+1):
                        raise ValueError('Invalid schedule number')
                    schedule = solutions[n-1]
            elif choice == '4':
                print(list(surgeries), list(rooms), slots)
                s = input('Surgery: '); r = input('Theatre: '); t = input('Slot: ')
                if s not in surgeries or r not in rooms or t not in slots:
                    raise ValueError('Unknown ID')
                locks[s] = (r,t)
                schedule = None
            elif choice == '5':
                locks.clear()
            elif choice == '6':
                if schedule is None:
                    print('Generate a schedule first.'); continue
                kind = input('Unavailable resource (theatre/surgeon): ')
                resource = input('Resource ID: '); slot = input('Slot: ')
                if slot not in slots or not ((kind=='theatre' and resource in rooms) or (kind=='surgeon' and resource in [v[0] for v in surgeries.values()])):
                    raise ValueError('Invalid resource or slot')
                new = repair(surgeries, rooms, slots, schedule, [(resource,slot)] if kind=='theatre' else [], [(resource,slot)] if kind=='surgeon' else [])
                if new is None:
                    print('Repair impossible.')
                else:
                    print('Changed surgeries:', [s for s in schedule if schedule[s]!=new[s]])
                    schedule = new
                    locks.clear()
                    print('Repair may release previous locks; locks cleared.')
                    show(schedule, surgeries, rooms, slots)
            elif choice == '7':
                if schedule is None:
                    print('Generate a schedule first.')
                    continue
                errors = check(surgeries, rooms, slots, schedule)
                if errors:
                    for error in errors:
                        print(error)
                else:
                    print('Valid schedule: no conflicts.')
            elif choice == '8':
                print(pd.read_csv('results.csv').groupby('mode')[['nodes','backtracks','ms']].mean().to_string())
            else:
                print('Invalid choice')
        except (ValueError, OSError, KeyError, AttributeError) as e:
            print('Error:', e)

if __name__ == '__main__':
    main()
