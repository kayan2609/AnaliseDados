import pandas as pd
import streamlit as st

st.set_page_config(page_title="Dashboard de Vendas", layout="wide")


@st.cache_data
def carregar_dados():
    try:
        return pd.read_excel("Dados.xlsx")
    except FileNotFoundError:
        return pd.DataFrame(
            columns=["FABRICANTE", "PRODUTO", "QUANTIDADE", "VALOR_UNITARIO", "TOTAL"]
        )


dados = carregar_dados()

st.title("📊 Análise de Dados - Dashboard")
st.subheader("Comparativo dos principais notebooks vendidos no Mercado Livre")

st.sidebar.title("🔍 Filtros")

fabricantes_disponiveis = dados["FABRICANTE"].unique().tolist() if not dados.empty else []
fabricantes = st.sidebar.multiselect("Empresas", fabricantes_disponiveis)

st.sidebar.divider()

st.sidebar.title("⚙️ Gerenciar Vendas")
acao_selecionada = st.sidebar.selectbox("Selecione a Ação", ["Cadastrar Novo", "Atualizar Venda", "Excluir Venda"])

if acao_selecionada == "Cadastrar Novo":
    with st.sidebar.form(key="form_cadastro", clear_on_submit=True):
        novo_fabricante = st.text_input("Nome do Fabricante")
        novo_produto = st.text_input("Nome do Produto")
        nova_quantidade = st.number_input("Quantidade", min_value=1, step=1, value=1)
        novo_valor = st.number_input("Valor Unitário (R$)", min_value=0.0, step=100.0, format="%.2f")

        if st.form_submit_button("Salvar Cadastro"):
            if novo_fabricante and novo_produto:
                nova_linha = pd.DataFrame([{
                    "FABRICANTE": novo_fabricante.strip().upper(),
                    "PRODUTO": novo_produto.strip(),
                    "QUANTIDADE": nova_quantidade,
                    "VALOR_UNITARIO": novo_valor,
                    "TOTAL": nova_quantidade * novo_valor
                }])
                dados = pd.concat([dados, nova_linha], ignore_index=True)
                dados.to_excel("Dados.xlsx", index=False)
                st.cache_data.clear()
                st.sidebar.success("Venda cadastrada com sucesso!")
                st.rerun()
            else:
                st.sidebar.error("Preencha todos os campos obrigatórios.")

elif acao_selecionada == "Atualizar Venda":
    if not dados.empty:
        lista_opcoes = [f"{idx} - {row['FABRICANTE']} | {row['PRODUTO']}" for idx, row in dados.iterrows()]
        item_selecionado = st.sidebar.selectbox("Escolha a venda para editar", lista_opcoes)
        idx_editar = int(item_selecionado.split(" - ")[0])

        registro_atual = dados.loc[idx_editar]

        with st.sidebar.form(key="form_atualizacao"):
            edit_fabricante = st.text_input("Fabricante", value=str(registro_atual["FABRICANTE"]))
            edit_produto = st.text_input("Produto", value=str(registro_atual["PRODUTO"]))
            edit_quantidade = st.number_input("Quantidade", min_value=1, step=1, value=int(registro_atual["QUANTIDADE"]))
            edit_valor = st.number_input("Valor Unitário (R$)", min_value=0.0, step=100.0, value=float(registro_atual["VALOR_UNITARIO"]), format="%.2f")

            if st.form_submit_button("Atualizar Dados"):
                dados.loc[idx_editar, "FABRICANTE"] = edit_fabricante.strip().upper()
                dados.loc[idx_editar, "PRODUTO"] = edit_produto.strip()
                dados.loc[idx_editar, "QUANTIDADE"] = edit_quantidade
                dados.loc[idx_editar, "VALOR_UNITARIO"] = edit_valor
                dados.loc[idx_editar, "TOTAL"] = edit_quantidade * edit_valor

                dados.to_excel("Dados.xlsx", index=False)
                st.cache_data.clear()
                st.sidebar.success("Venda atualizada com sucesso!")
                st.rerun()
    else:
        st.sidebar.warning("Não há dados cadastrados para editar.")

elif acao_selecionada == "Excluir Venda":
    if not dados.empty:
        lista_opcoes = [f"{idx} - {row['FABRICANTE']} | {row['PRODUTO']}" for idx, row in dados.iterrows()]
        item_selecionado = st.sidebar.selectbox("Escolha a venda para excluir", lista_opcoes)
        idx_deletar = int(item_selecionado.split(" - ")[0])

        if st.sidebar.button("Confirmar Exclusão"):
            dados = dados.drop(index=idx_deletar).reset_index(drop=True)
            dados.to_excel("Dados.xlsx", index=False)
            st.cache_data.clear()
            st.sidebar.success("Venda excluída com sucesso!")
            st.rerun()
    else:
        st.sidebar.warning("Não há dados para excluir.")

dados_filtrados = dados[dados["FABRICANTE"].isin(fabricantes)] if fabricantes else dados

st.write("Quantidade de empresas analisadas: ", dados_filtrados["FABRICANTE"].nunique() if not dados_filtrados.empty else 0)

if not dados_filtrados.empty:
    col1, col2 = st.columns(2)

    with col1:
        st.metric("TOTAL RECEITA BRUTA", f"R$ {dados_filtrados['TOTAL'].sum():,.2f}")
    with col2:
        st.metric("MÉDIA RECEITA BRUTA", f"R$ {dados_filtrados['TOTAL'].mean():,.2f}")

    st.write("### Gráfico de Barras - Total de Vendas (R$)")
    st.bar_chart(dados_filtrados.groupby("FABRICANTE")["TOTAL"].sum())

    st.write("### Gráfico de Linhas - Média de Vendas (R$)")
    st.line_chart(dados_filtrados.groupby("FABRICANTE")["TOTAL"].mean())

    mais_vendido = dados_filtrados.loc[dados_filtrados["QUANTIDADE"].idxmax()]
    st.metric("Produto mais vendido", mais_vendido["PRODUTO"])

    st.subheader("Ranking de empresas por TOP ONE 🥇")
    ranking = dados_filtrados.groupby("FABRICANTE")["TOTAL"].sum().sort_values(ascending=False)
    st.dataframe(ranking)
else:
    st.warning("Nenhum dado encontrado para exibição.")