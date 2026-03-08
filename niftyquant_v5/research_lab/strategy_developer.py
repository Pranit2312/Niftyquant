from research_lab.strategy_ranker import select_top_strategies

def load_live_strategies():

    strategies = select_top_strategies(10)

    return strategies