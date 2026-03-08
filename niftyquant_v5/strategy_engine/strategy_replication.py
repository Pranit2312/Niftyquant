def replicate_strategy(strategy, assets):

    strategies = []

    for asset in assets:

        strategies.append((strategy, asset))

    return strategies