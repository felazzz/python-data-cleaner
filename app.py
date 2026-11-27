"""Streamlit interface for the Data Cleaner."""
from pathlib import Path
import json
import pandas as pd
import streamlit as st
from src.processing import Options, read_csv, clean, quality

st.set_page_config(page_title="Data Cleaner", page_icon="◈", layout="wide")
st.markdown("""<style>.block-container{max-width:1200px;padding-top:2rem} [data-testid=stMetric]{background:#f2f7f6;padding:16px;border-radius:12px} h1{color:#113f3a}</style>""", unsafe_allow_html=True)
st.title("◈ Data Cleaner")
st.caption("Inspecione, escolha os tratamentos e exporte uma nova cópia. O arquivo original permanece intacto.")
with st.sidebar:
    st.header("1 · Fonte de dados")
    source = st.radio("Origem", ["Dados demonstrativos", "Enviar CSV"])
    upload = st.file_uploader("Arquivo CSV", type=['csv']) if source == "Enviar CSV" else None
    sep_label = st.selectbox("Separador", ["Vírgula (,)", "Ponto e vírgula (;)", "Tabulação"])
    separator = {"Vírgula (,)": ",", "Ponto e vírgula (;)": ";", "Tabulação": "\t"}[sep_label]
    encoding = st.selectbox("Codificação", ['utf-8-sig', 'utf-8', 'latin-1'])
if source == "Enviar CSV" and upload is None:
    st.info("Envie um CSV para começar.")
    st.stop()
try:
    data = upload.getvalue() if upload else Path(__file__).parent.joinpath('data/sample_data.csv').read_bytes()
    original = read_csv(data, separator, encoding)
    if original.empty and len(original.columns) == 0:
        raise ValueError("O CSV não possui colunas.")
except (ValueError, UnicodeError, pd.errors.ParserError, pd.errors.EmptyDataError) as exc:
    st.error(f"Não foi possível ler o CSV. Verifique separador e codificação: {exc}")
    st.stop()
if source == "Dados demonstrativos":
    st.info("Dados fictícios para demonstração. Os campos são lidos inicialmente como texto.")
with st.sidebar:
    st.header("2 · Tratamentos")
    normalize = st.checkbox("Padronizar nomes de colunas")
    trim = st.checkbox("Remover espaços externos dos textos")
    empty = st.checkbox("Converter textos vazios em ausentes")
    duplicates = st.checkbox("Remover linhas duplicadas")
    action_label = st.selectbox("Valores ausentes", ['Manter', 'Excluir linhas', 'Preencher com mediana numérica'])
    action = {'Manter':'keep', 'Excluir linhas':'drop', 'Preencher com mediana numérica':'fill'}[action_label]
    cols = st.multiselect("Colunas para tratar ausências", list(original.columns)) if action != 'keep' else []
    st.caption("Conversão: uma coluna com valores inválidos é mantida integralmente como estava. Datas usam dia/mês/ano.")
    number_cols = st.multiselect("Converter para número", list(original.columns))
    date_cols = st.multiselect("Converter para data", [c for c in original.columns if c not in number_cols])
options = Options(normalize, trim, empty, duplicates, action, cols, {**{c:'number' for c in number_cols}, **{c:'date' for c in date_cols}})
try:
    cleaned, log = clean(original, options)
    before, after = quality(original), quality(cleaned)
except (ValueError, TypeError) as exc:
    st.error(f"Não foi possível aplicar os tratamentos: {exc}")
    st.stop()
st.header("3 · Qualidade dos dados")
a,b,c,d = st.columns(4)
a.metric("Linhas", after['rows'], after['rows']-before['rows'])
b.metric("Colunas", after['columns'])
c.metric("Células ausentes", after['missing'], after['missing']-before['missing'], delta_color='inverse')
d.metric("Linhas duplicadas", after['duplicates'], after['duplicates']-before['duplicates'], delta_color='inverse')
st.caption("Ausentes incluem células vazias ou só com espaços. Duplicatas são linhas idênticas após a importação.")
t1,t2,t3 = st.tabs(['Prévia tratada', 'Base original', 'Relatório'])
with t1: st.dataframe(cleaned, width='stretch')
with t2: st.dataframe(original, width='stretch')
with t3:
    st.subheader('Ausências por coluna')
    st.write('Antes')
    st.dataframe(pd.DataFrame.from_dict(before['missing_by_column'], orient='index', columns=['ausentes']), width='stretch')
    st.write('Depois')
    st.dataframe(pd.DataFrame.from_dict(after['missing_by_column'], orient='index', columns=['ausentes']), width='stretch')
    st.subheader('Tratamentos aplicados')
    for item in log or ['Nenhum tratamento selecionado.']: st.write('• ' + item)
report = {'antes':before, 'depois':after, 'tratamentos':log, 'observacao':'Ausentes incluem textos vazios; dados originais não foram modificados.'}
st.header('4 · Exportar')
x,y = st.columns(2)
x.download_button('Baixar CSV tratado', cleaned.to_csv(index=False).encode('utf-8-sig'), 'dados_tratados.csv', 'text/csv')
y.download_button('Baixar relatório JSON', json.dumps(report, ensure_ascii=False, indent=2).encode('utf-8'), 'relatorio_qualidade.json', 'application/json')
