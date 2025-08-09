import pandas as pd
import numpy as np
from dashboard import zscore, load_universe

def test_zscore():
    # Create a sample pandas Series
    data = pd.Series([1, 2, 3, 4, 5])

    # Calculate expected z-scores
    mean = data.mean()
    std = data.std()
    expected_zscores = (data - mean) / std

    # Calculate z-scores using the function
    actual_zscores = zscore(data)

    # Assert that the calculated z-scores are close to the expected values
    pd.testing.assert_series_equal(expected_zscores, actual_zscores)

def test_zscore_with_nan():
    # Create a sample pandas Series with a NaN value
    data = pd.Series([1, 2, np.nan, 4, 5])

    # Calculate z-scores using the function, which should handle NaNs
    actual_zscores = zscore(data)

    # Manually calculate expected z-scores for non-NaN values
    non_nan_data = data.dropna()
    mean = non_nan_data.mean()
    std = non_nan_data.std()
    expected_zscores_non_nan = (non_nan_data - mean) / std

    # Check that non-NaN values are correct
    pd.testing.assert_series_equal(expected_zscores_non_nan, actual_zscores.dropna())

    # Check that the NaN value remains NaN
    assert pd.isna(actual_zscores[2])

def test_load_universe():
    # This test assumes the 'data/universe.csv' file exists and is correctly formatted.
    # The setup for this test is done in the previous plan steps.
    df = load_universe()

    # Check that the returned object is a pandas DataFrame
    assert isinstance(df, pd.DataFrame)

    # Check for expected columns
    expected_columns = ["Ticker", "Name", "Region", "Market"]
    assert all(col in df.columns for col in expected_columns)

    # Check that the DataFrame is not empty
    assert not df.empty

    # Check that Ticker column has no leading/trailing spaces
    assert df["Ticker"].equals(df["Ticker"].str.strip())
