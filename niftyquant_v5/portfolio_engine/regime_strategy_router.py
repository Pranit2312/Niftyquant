def select_strategy(regime) :

    if regime == "bull" :
        return "ml"
    
    elif regime == "sideways" :
        return "mean_reversion"
    
    elif regime == "high_vol" :
        return "momentum"
    
    else :
        return "ml"