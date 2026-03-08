from multiprocessing import Pool

def run_strategy(func, data):

    return func(data)

def run_cluster(strategies, data):

    with Pool(len(strategies)) as p:

        results = p.starmap(run_strategy, [(s,data) for s in strategies])

    return results