import os
import sys

# -------------------------
# Fix module path
# -------------------------

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

sys.path.append(BASE_DIR)

# -------------------------
# Imports
# -------------------------

from research_lab.feature_generator import generate_features
from research_lab.strategy_generator import generate_strategy
from research_lab.strategy_evaluator import evaluate_strategy
from research_lab.strategy_library import save_strategy
from research_lab.strategy_ranker import rank_strategies

def run_research(df, iterations=500):

    df_feat = generate_features(df)

    df = df.join(df_feat)

    for _ in range(iterations):

        strategy = generate_strategy()

        score = evaluate_strategy(df, strategy)

        if score > 1.2:   # profitable threshold

            save_strategy(strategy, score)

        ranked = rank_strategies()

        print("Top strategies found : ",len(ranked))