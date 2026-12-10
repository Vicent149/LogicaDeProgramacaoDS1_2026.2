import os
from datetime import datetime

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Ibiapaba Petshop", layout="wide")

arq_clientes = "clientes.txt"
arq_pets = "pets.txt"
ARQUIVO_PRODUTOS = "petshop_produtos.csv"
ARQUIVO_VENDAS = "petshop_vendas.csv"
ARQUIVO_AGENDAMENTOS = "petshop_agendamentos.csv"


def carregar_linhas(caminho):
    if not os.path.exists(caminho):
        return []
    with open(caminho, "r", encoding="utf-8") as arquivo:
        return [linha.strip() for linha in arquivo if linha.strip()]


def carregar_csv(caminho):
    if os.path.exists(caminho):
        return pd.read_csv(caminho).to_dict(orient="records")
    return []


def salvar_csv(caminho, lista):
    pd.DataFrame(lista).to_csv(caminho, index=False)


if "produtos" not in st.session_state:
    st.session_state.produtos = carregar_csv(ARQUIVO_PRODUTOS)
if "vendas" not in st.session_state:
    st.session_state.vendas = carregar_csv(ARQUIVO_VENDAS)
if "agendamentos" not in st.session_state:
    st.session_state.agendamentos = carregar_csv(ARQUIVO_AGENDAMENTOS)


def calcular_total(preco, quantidade, percentual_desconto=0):
    subtotal = preco * quantidade
    desconto = subtotal * percentual_desconto
    total = subtotal - desconto

    return subtotal, desconto, total


PRECOS_SERVICOS = {
    "banho": 40.0,
    "tosa": 35.0,
    "cuidados Complementares": 20.0,
    "higiene bucal": 25.0,
    "consultas de rotina": 80.0,
    "vacinação": 60.0,
}

st.sidebar.title("🐾 Ibiapaba Petshop")
pagina = st.sidebar.radio(
    "Navegação",
    ["Cadastro", "Agendamento", "Estoque", "Produtos", "Relatório"],
)

if pagina == "Cadastro":
    st.title("Cadastro de Clientes e Pets")
    st.caption("Cadastre primeiro o cliente e, em seguida, vincule o pet a ele.")
    st.divider()

    col1, col2 = st.columns(2, gap="large")

    with col1:
        with st.container(border=True):
            st.subheader("Dados do cliente")
            nome_h = st.text_input("Nome do cliente:")
            tel = st.text_input("Telefone:")
            if st.button("Salvar cliente", type="primary", key="btn_cliente"):
                if nome_h.strip() and tel.strip():
                    with open(arq_clientes, "a", encoding="utf-8") as arquivo:
                        arquivo.write(f"{nome_h.strip()} | {tel.strip()}\n")
                    st.success("Cliente salvo com sucesso!")
                else:
                    st.warning("Preencha nome e telefone.")

    with col2:
        with st.container(border=True):
            st.subheader("Dados do pet")
            clientes = carregar_linhas(arq_clientes)
            if not clientes:
                st.info("Cadastre pelo menos um cliente antes de cadastrar um pet.")
            else:
                dono = st.selectbox("Dono do pet", clientes)
                nome_p = st.text_input("Nome do pet:")
                esp = st.selectbox("Espécie", ["Cão", "Gato"])
                port = st.selectbox("Porte", ["Pequeno", "Médio", "Grande"])
                if st.button("Salvar pet", type="primary", key="btn_pet"):
                    if nome_p.strip():
                        with open(arq_pets, "a", encoding="utf-8") as arquivo:
                            arquivo.write(
                                f"{dono} dono do pet: {nome_p.strip()} | {esp} | {port}\n"
                            )
                        st.success("pet salvo")
                    else:
                        st.warning("digite o nome do pet")

elif pagina == "Agendamento":
    st.title("Agendamento de Serviços")

    pets = carregar_linhas(arq_pets)

    if not pets:
        st.warning("cadastre pelo menos um pet antes de agendar.")
    else:
        pet = st.selectbox("escolha o pet", pets)
        data = st.date_input("data do agendamento:")
        hora = st.time_input("hora do agendamento:")
        servicos_e = st.multiselect(
            "serviços",
            ["banho", "tosa"],
        )
        servicos_v = st.multiselect(
            "serviços veterinários", ["consultas de rotina", "vacinação"]
        )
        servicos = servicos_e + servicos_v

        subtotal_servicos = sum(PRECOS_SERVICOS[s] for s in servicos)

        desconto_percentual = 0.10 if "Banho" in servicos and "Tosa" in servicos else 0

        subtotal, desconto, total = calcular_total(
            subtotal_servicos, 1, desconto_percentual
        )
        st.write(f"Subtotal: R$ {subtotal:.2f}")
        st.write(f"Desconto: R$ {desconto:.2f}")
        st.write(f"**Total a pagar: R$ {total:.2f}**")
        st.write(f"total dos serviços: R$ {total:.2f}")

        if st.button("salvar agendamento", type="primary"):
            if not servicos:
                st.warning("escolha pelo menos um serviço estético ou veterinário.")
            else:
                st.session_state.agendamentos.append({
                    "pet": pet,
                    "servicos": ", ".join(servicos),
                    "total": round(total, 2),
                })
                salvar_csv(ARQUIVO_AGENDAMENTOS, st.session_state.agendamentos)
                st.success("agendamento salvo com sucesso")

    if st.session_state.agendamentos:
        st.subheader("agendamentos")
        st.dataframe(st.session_state.agendamentos, use_container_width=True)

elif pagina == "Estoque":
    st.title("Cadastro de Estoque")

    nome = st.text_input("nome do produto")
    categoria = st.selectbox(
        "Categoria", ["Alimento", "Higiene", "Brinquedos"]
    )
    preco = st.number_input("preço")
    estoque = st.number_input("quantidade em estoque")

    if st.button("salvar produto"):
        if nome.strip() == "":
            st.error("nome vazio")
        elif preco <= 0:
            st.error("preço vazio")
        else:
            novo_produto = {
                "nome": nome.strip(),
                "categoria": categoria,
                "preco": float(preco),
                "estoque": int(estoque),
            }
            st.session_state.produtos.append(novo_produto)
            salvar_csv(ARQUIVO_PRODUTOS, st.session_state.produtos)
            st.success(f"produto '{nome}' cadastrado")

    st.subheader("produtos em estoque")
    if len(st.session_state.produtos) > 0:
        st.dataframe(st.session_state.produtos, use_container_width=True)
    else:
        st.info("nenhum produto cadastrado")

elif pagina == "Produtos":
    st.title("venda de produtos e alimentos")

    if len(st.session_state.produtos) == 0:
        st.warning("cadastre pelo menos um produto no Estoque antes de vender.")
    else:
        nomes_produtos = [p["nome"] for p in st.session_state.produtos]
        escolha = st.selectbox("selecione o produto", nomes_produtos)
        qtd = st.number_input("quantidade")

        # Encontrar o produto escolhido na lista
        produto_sel = None
        for p in st.session_state.produtos:
            if p["nome"] == escolha:
                produto_sel = p
                break

        total = calcular_total(
            produto_sel["preco"], qtd
)

        st.write(f"estoque disponível: **{produto_sel['estoque']}** unidades")
        st.write(f"total:R$ {total:.2f}")

        if st.button("confirmar Venda", type="primary"):
            if qtd > produto_sel["estoque"]:
                st.error("estoque insuficiente")
            else:
                produto_sel["estoque"] -= int(qtd)
                st.session_state.vendas.append({
                    "produto": produto_sel["nome"],
                    "quantidade": int(qtd),
                    "total": round(total, 2),
                })
                salvar_csv(ARQUIVO_PRODUTOS, st.session_state.produtos)
                salvar_csv(ARQUIVO_VENDAS, st.session_state.vendas)
                st.success(f"total:{total:.2f}")

elif pagina == "Relatório" :
    st.title("relatório ")
    st.divider()

    vendas = st.session_state.vendas
    agendamentos = st.session_state.agendamentos

    faturamento_produtos = sum(venda["total"] for venda in vendas)

    faturamento_servicos = sum(agendamento["total"] for agendamento in agendamentos)

    faturamento_total = (faturamento_produtos + faturamento_servicos)
    quantidade_vendas = len(vendas)
    quantidade_agendamentos = len(agendamentos)
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("faturamento total", f"R$ {faturamento_total:.2f}")
    with col2:
        st.metric("vendas de produtos", quantidade_vendas)
    with col3:
        st.metric("agendamentos", quantidade_agendamentos)
        st.divider()
        st.subheader("faturamento por categoria")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("produtos", f"R$ {faturamento_produtos:.2f}")
    with col2:
        st.metric("serviços", f"R$ {faturamento_servicos:.2f}")
        st.divider()
        st.subheader("histórico de vendas")
    if vendas:
        st.dataframe(vendas,use_container_width=True)
    else:
        st.info("sem vendas")
        st.divider()
        st.subheader("historico")
    if agendamentos:
        st.dataframe(agendamentos,use_container_width=True)
    else:
        st.info("Nenhum agendamento registrado.")
        st.divider()
        st.success(
        f"Faturamento geral do petshop: R$ {faturamento_total:.2f}"
    )