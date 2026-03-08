from .features import create_features

def build_features_from_df(df, stock_name):

    temp_path = f"storage/{stock_name}_temp.csv"
    df.to_csv(temp_path, index=False)

    data = create_features(temp_path)

    return data