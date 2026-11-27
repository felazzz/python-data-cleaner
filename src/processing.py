"""Explicit, non-destructive CSV cleaning operations."""
from dataclasses import dataclass, field
from io import BytesIO
import re
import unicodedata
import pandas as pd

@dataclass
class Options:
    normalize_columns: bool = False
    trim_text: bool = False
    empty_as_missing: bool = False
    remove_duplicates: bool = False
    missing_action: str = "keep"
    missing_columns: list[str] = field(default_factory=list)
    conversions: dict[str, str] = field(default_factory=dict)

def read_csv(data: bytes, separator: str = ",", encoding: str = "utf-8") -> pd.DataFrame:
    """Read CSV as text to avoid implicit conversions and preserve values."""
    if not data:
        raise ValueError("O arquivo está vazio.")
    return pd.read_csv(BytesIO(data), sep=separator, encoding=encoding, dtype=str,
                       keep_default_na=False, skip_blank_lines=False)

def normalized_names(columns: list[str]) -> list[str]:
    """Normalize labels and resolve collisions without dropping columns."""
    result = []
    for name in columns:
        text = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode().lower()
        base = re.sub(r"[^a-z0-9]+", "_", text).strip("_") or "coluna"
        candidate, suffix = base, 2
        while candidate in result:
            candidate = f"{base}_{suffix}"
            suffix += 1
        result.append(candidate)
    return result

def quality(df: pd.DataFrame) -> dict:
    """Count missing values, blank cells and duplicate rows separately."""
    blanks = df.map(lambda x: isinstance(x, str) and not x.strip())
    missing = df.isna() | blanks
    return {"rows": len(df), "columns": len(df.columns), "missing": int(missing.sum().sum()),
            "duplicates": int(df.duplicated().sum()), "missing_by_column": missing.sum().astype(int).to_dict()}

def clean(df: pd.DataFrame, options: Options) -> tuple[pd.DataFrame, list[str]]:
    """Apply chosen steps to a copy; reject conversions with invalid values."""
    result = df.copy(deep=True)
    log = []
    if options.trim_text:
        result = result.map(lambda x: x.strip() if isinstance(x, str) else x)
        log.append("Espaços externos removidos dos textos.")
    if options.empty_as_missing:
        result = result.map(lambda x: pd.NA if isinstance(x, str) and not x.strip() else x)
        log.append("Textos vazios convertidos em valores ausentes.")
    for column, target in options.conversions.items():
        if column not in result.columns:
            raise ValueError(f"Coluna inexistente: {column}")
        source = result[column]
        nonempty = source.notna() & source.astype('string').str.strip().ne('').fillna(False)
        if target == 'number':
            converted = pd.to_numeric(source.where(nonempty), errors='coerce')
        elif target == 'date':
            converted = pd.to_datetime(source.where(nonempty), errors='coerce', dayfirst=True)
        else:
            raise ValueError(f"Tipo não suportado: {target}")
        failed = int((nonempty & converted.isna()).sum())
        if failed:
            log.append(f"{column}: conversão cancelada; {failed} valor(es) inválido(s) preservado(s).")
        else:
            result[column] = converted
            log.append(f"{column}: convertido para {target}.")
    columns = options.missing_columns
    if any(c not in result.columns for c in columns):
        raise ValueError("Coluna selecionada para ausentes não existe.")
    if options.missing_action == 'drop' and columns:
        mask = result[columns].map(lambda x: pd.isna(x) or (isinstance(x, str) and not x.strip())).any(axis=1)
        count = int(mask.sum())
        result = result.loc[~mask].copy()
        log.append(f"{count} linha(s) com ausências removida(s).")
    elif options.missing_action == 'fill' and columns:
        for c in columns:
            if not pd.api.types.is_numeric_dtype(result[c]):
                log.append(f"{c}: preenchimento ignorado; coluna não numérica.")
                continue
            median = result[c].median()
            if pd.isna(median):
                log.append(f"{c}: sem mediana disponível.")
            else:
                result[c] = result[c].fillna(median)
                log.append(f"{c}: ausências preenchidas com mediana {median}.")
    elif options.missing_action not in ('keep', 'drop', 'fill'):
        raise ValueError("Tratamento de ausentes inválido.")
    if options.remove_duplicates:
        before = len(result)
        result = result.drop_duplicates().copy()
        log.append(f"{before-len(result)} duplicata(s) removida(s).")
    if options.normalize_columns:
        old = list(result.columns)
        result.columns = normalized_names(old)
        log.append("Colunas: " + "; ".join(f"{a} → {b}" for a,b in zip(old,result.columns)))
    return result, log
