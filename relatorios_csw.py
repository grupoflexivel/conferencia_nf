import pandas as pd
from configs import COLUNAS_IMPORTADAS,valores_vazios
from limpeza import limpar_chave_acesso,limpar_cnpj_cpf,limpar_numero_documento
from excel_utils import ler_excel_com_colunas_obrigatorias

def carregar_relatorio_csw(arquivo: str) -> pd.DataFrame:
    colunas_erp = COLUNAS_IMPORTADAS["erp"].copy()
    cabecalho = pd.read_excel(arquivo, nrows=0).columns

    # O Consistem passou a exportar "Valor Total" em vez de "Valor".
    # Mantém a leitura dos relatórios antigos e normaliza ambos para o mesmo
    # nome usado pelo restante do comparador.
    if "Valor" not in cabecalho and "Valor Total" in cabecalho:
        colunas_erp[colunas_erp.index("Valor")] = "Valor Total"

    dataframe = ler_excel_com_colunas_obrigatorias(
        arquivo,
        usecols=colunas_erp,
        colunas_cabecalho=cabecalho,
        skipfooter=1,
        dtype={
            "Documento": str,
            "©CNPJ/CPF/CEI": str,
            "Chave Nf-e": str,
        },
        na_values=valores_vazios,
    )

    return dataframe.rename(columns={"Valor Total": "Valor"})


def padronizar_colunas_csw(dataframe: pd.DataFrame) -> pd.DataFrame:
    dataframe = dataframe.rename(
        columns={
            "Documento": "Numero_Documento",
            "©CNPJ/CPF/CEI": "CNPJ/CPF",
            "Fornecedor": "NomeEmitente",
            "Chave Nf-e": "ChaveAcesso"
        }
    )

    dataframe["Numero_Documento"] = dataframe["Numero_Documento"].apply(limpar_numero_documento)

    dataframe["ChaveAcesso"] = dataframe["ChaveAcesso"].apply(limpar_chave_acesso)

    dataframe["CNPJ/CPF"] = dataframe["CNPJ/CPF"].apply(limpar_cnpj_cpf)
    
    dataframe["Valor"] = pd.to_numeric(
        dataframe["Valor"],
        errors="coerce"
    )

    return dataframe

def concatenar_relatorios_erp(arquivo_notas_entrada: str, arquivo_notas_devolucao: str) -> pd.DataFrame:
    # O ERP é obrigatório, mas basta um dos dois (entrada e/ou devolução).
    arquivos_erp = [
        arquivo for arquivo in (arquivo_notas_entrada, arquivo_notas_devolucao)
        if arquivo
    ]

    if not arquivos_erp:
        raise ValueError(
            "É obrigatório carregar ao menos um relatório do ERP "
            "(Notas de Entrada ou de Devolução do Consistem)."
        )

    df_erp = pd.concat(
        [carregar_relatorio_csw(arquivo) for arquivo in arquivos_erp],
        ignore_index=True,
    )

    df_erp = padronizar_colunas_csw(df_erp)

    return df_erp
