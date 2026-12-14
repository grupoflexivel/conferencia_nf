from pathlib import Path

import pandas as pd


def ler_excel_com_colunas_obrigatorias(
    arquivo,
    *,
    usecols: list[str],
    colunas_cabecalho=None,
    **opcoes_leitura,
) -> pd.DataFrame:
    """Lê uma planilha e informa com clareza quando faltam colunas esperadas."""
    if colunas_cabecalho is None:
        aba = opcoes_leitura.get("sheet_name", 0)
        colunas_cabecalho = pd.read_excel(
            arquivo,
            sheet_name=aba,
            nrows=0,
        ).columns

    colunas_ausentes = [
        coluna for coluna in usecols
        if coluna not in colunas_cabecalho
    ]

    if colunas_ausentes:
        nome_arquivo = (
            getattr(arquivo, "filename", None)
            or getattr(arquivo, "name", None)
            or arquivo
        )
        nome_arquivo = Path(str(nome_arquivo)).name

        nomes_colunas = ", ".join(f'"{coluna}"' for coluna in colunas_ausentes)
        if len(colunas_ausentes) == 1:
            descricao_ausencia = f"A coluna {nomes_colunas} não foi encontrada"
        else:
            descricao_ausencia = f"As colunas {nomes_colunas} não foram encontradas"

        raise ValueError(
            "As colunas encontradas no arquivo não correspondem às esperadas. "
            f'{descricao_ausencia} no arquivo "{nome_arquivo}". '
            "Verifique se o relatório selecionado é o correto e se o nome da coluna foi alterado."
        )

    return pd.read_excel(arquivo, usecols=usecols, **opcoes_leitura)


def formatar_planilha_excel(
    writer,
    colunas: list,
    nome_aba: str,
    largura_padrao: int = 28
) -> None:
    workbook = writer.book
    worksheet = writer.sheets[nome_aba]

    formato_cabecalho = workbook.add_format({
        "bold": True,
        "align": "center",
        "valign": "vcenter",
        "text_wrap": True,
         "locked": True
    })

    formato_editavel = workbook.add_format({
        "locked": False
    })

    # Libera todas as células da planilha para edição
    worksheet.set_column(0, len(colunas) - 1, largura_padrao, formato_editavel)

    worksheet.freeze_panes(1, 0)

    # Reescreve somente o cabeçalho como bloqueado
    for indice_coluna, nome_coluna in enumerate(colunas):
        worksheet.write(0, indice_coluna, nome_coluna, formato_cabecalho)

    # Cria o filtro no cabeçalho
    ultima_linha = worksheet.dim_rowmax

    if ultima_linha is None:
        ultima_linha = 0

    worksheet.autofilter(
        0,
        0,
        ultima_linha,
        len(colunas) - 1
    )  

    # Protege a aba, mas só o que estiver com locked=True fica bloqueado
    worksheet.protect(
        options={
            "format_cells": True,
            "format_columns": True,
            "format_rows": True,
            "insert_columns": False,
            "delete_columns": False,
            "insert_rows": True,
            "delete_rows": True,
            "sort": True,
            "autofilter": True
        }
    )
