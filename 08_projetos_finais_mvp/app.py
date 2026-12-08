import os
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="ibiapaba petshop", page_icon="🐾", layout="wide"
)

arq_clientes = "clientes.txt"
arq_pets = "pets.txt"


def carregar_clientes():
  if not os.path.exists(arq_clientes):
    return []
  else:
    with open(arq_clientes, "r", encoding="utf-8") as arquivo:
      return [linha.strip() for linha in arquivo if linha.strip()]

def carregar_pets():
  if not os.path.exists(arq_pets):
    return []
  else:
    with open(arq_pets, "r", encoding="utf-8") as arquivo:
      return [linha.strip() for linha in arquivo if linha.strip()]

if "menu_atual" not in st.session_state:
  st.session_state.menu_atual = "Cadastro"

opcoes = [
    ("Cadastro", "Cadastro"),
    ("Agendamento", "Agendamento"),
    ("Produtos", "Produtos"),
    ("Relatório", "Relatório"),
]

with st.sidebar:
  st.title("ibiapaba petshop")

  for rotulo, chave in opcoes:
    ativa = st.session_state.menu_atual == chave
    if st.button(
        rotulo,
        key=f"nav_{chave}",
        use_container_width=True,
        type="primary" if ativa else "secondary",
    ):
      st.session_state.menu_atual = chave
      st.rerun()

menu = st.session_state.menu_atual

if menu == "Cadastro":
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
          st.rerun()
        else:
          st.warning("Preencha nome e telefone.")

  with col2:
    with st.container(border=True):
      st.subheader("Dados do pet")
      clientes = carregar_clientes()
      if not clientes:
        st.info("Cadastre pelo menos um cliente antes de cadastrar um pet.")
      else:
        dono = st.selectbox("Dono do pet", clientes)
        nome_p = st.text_input("Nome do pet:")
        cat = st.selectbox("Espécie", ["Cão", "Gato"])
        port = st.selectbox("Porte", ["Pequeno", "Médio", "Grande"])
        if st.button("Salvar pet", type="primary", key="btn_pet"):
          if nome_p.strip():
            with open(arq_pets, "a", encoding="utf-8") as arquivo:
              arquivo.write(
                  f"Dono: {dono} | Pet: {nome_p.strip()} | {cat} | {port}\n"
              )
            st.success("Pet salvo com sucesso!")
          else:
            st.warning("Digite o nome do pet.")

elif menu == "Agendamento":
  st.title("Agendamento de Serviços")
  pets = carregar_pets()
  pet = st.selectbox("escolha o pet", pets)

  if not pets:
    st.info("Cadastre pelo menos um pet ")

  data = st.date_input("Digite a data do agendamento:")
  hora = st.time_input("Digite a hora do agendamento:")
  serviços_e = st.multiselect("Escolha os serviços estéticos",["Banho", "tosa", "Cuidados Complementares", "Higiene bocal"],)
  serviços_v = st.multiselect("Escolha os serviços veterinarios",["Consultas de rotina","Vacinação"])
  servicos_escolhidos = serviços_e + serviços_v
  preço_base = {"banho":40.0,"tosa":35.0,"Cuidados Complementares":20.0,"Higiene bocal":25.0,"Consultas de rotina":80.0,"Vacinação":60.0}
  # def calcular_valor_servico(servicos_escolhidos, port):

  if st.button("Salvar", key="btn_serviços"):
    servicos_escolhidos = serviços_e + serviços_v
  if not serviços_e and not serviços_v:
    st.warning("Escolha pelo menos um serviço estético ou veterinário")

elif menu == "Produtos":
  st.title("Venda de Produtos e Alimentos")

  produto = {"Produto": "Shampoo", "Categoria": "Higiene", "Preço": 30.00}

  if "carrinho" not in st.session_state:
    st.session_state.carrinho = []

  col1, col2 = st.columns([3, 1], gap="large")

  with col1:
    st.subheader("Catálogo")
    with st.container(border=True):
      c1, c2, c3 = st.columns([3, 2, 1])
      c1.write(produto["Produto"])
      c2.write(f"R$ {produto['Preço']:.2f}")
      if c3.button("Adicionar", key="add_produto"):
        st.session_state.carrinho.append(produto)
        st.rerun()

  with col2:
    st.subheader("Carrinho")
    if not st.session_state.carrinho:
      st.info("Carrinho vazio.")
    else:
      total = 0
      for item in st.session_state.carrinho:
        st.write(f"{item['Produto']} - R$ {item['Preço']:.2f}")
        total += item["Preço"]
      st.write(f"**Total: R$ {total:.2f}**")

      if st.button("Finalizar compra", type="primary"):
        st.session_state.carrinho = []
        st.rerun()

elif menu == "Relatório":
  st.title("Relatório Financeiro")