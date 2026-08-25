import pandas as pd


def chronological_split(df: pd.DataFrame, train_fraction: float, validation_fraction: float):
    n = len(df)
    a, b = int(n * train_fraction), int(n * (train_fraction + validation_fraction))
    if not (0 < a < b < n):
        raise ValueError("Invalid chronological split")
    split = pd.Series("test", index=df.index)
    split.iloc[:a] = "train"
    split.iloc[a:b] = "validation"
    return split
