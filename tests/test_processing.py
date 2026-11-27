import pandas as pd
import pytest
from src.processing import Options, clean, quality, read_csv, normalized_names

def test_import_preserves_text_and_missing_counts():
    df = read_csv(b'id,name\n001, Ana \n002,\n')
    assert df.iloc[0, 0] == '001'
    assert quality(df)['missing'] == 1

def test_clean_is_opt_in_and_original_unchanged():
    df = pd.DataFrame({' Nome ': [' Ana ', ' Ana ', '']})
    result, log = clean(df, Options(trim_text=True, empty_as_missing=True, remove_duplicates=True, normalize_columns=True))
    assert df.iloc[0, 0] == ' Ana '
    assert len(df) == 3 and len(result) == 2
    assert list(result.columns) == ['nome'] and pd.isna(result.iloc[1, 0])
    assert log

def test_names_collision():
    assert normalized_names(['A', 'á', 'a_2', '']) == ['a', 'a_2', 'a_2_2', 'coluna']

def test_conversion_never_loses_invalid_values():
    df = pd.DataFrame({'x': ['1', 'bad', '']})
    out, log = clean(df, Options(conversions={'x': 'number'}))
    assert out['x'].tolist() == ['1', 'bad', '']
    assert 'cancelada' in log[0]

def test_median_and_drop():
    df = pd.DataFrame({'x':['1', '', '3']})
    out, _ = clean(df, Options(empty_as_missing=True, conversions={'x':'number'}, missing_action='fill', missing_columns=['x']))
    assert out['x'].tolist() == [1, 2, 3]
    out, _ = clean(df, Options(missing_action='drop', missing_columns=['x']))
    assert len(out) == 2

def test_invalid_input():
    with pytest.raises(ValueError): read_csv(b'')
    with pytest.raises(ValueError): clean(pd.DataFrame({'x':[1]}), Options(conversions={'x':'unknown'}))
