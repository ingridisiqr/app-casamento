import json
import os
from datetime import date, datetime
from typing import List, Dict, Any

import streamlit as st

st.set_page_config(page_title="Planejador de Casamento", page_icon="💍", layout="wide")

DATA_FILE = "casamento_data.json"


def load_data() -> Dict[str, Any]:
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "detalhes": [],
        "tarefas": [],
        "gastos": [],
    }



def save_data(data: Dict[str, Any]) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


if "db" not in st.session_state:
    st.session_state.db = load_data()


def persist():
    save_data(st.session_state.db)


# ---------- helpers ----------
def moeda(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")



def next_id(items: List[Dict[str, Any]]) -> int:
    return max((item.get("id", 0) for item in items), default=0) + 1



def parcela_total(item: Dict[str, Any]) -> float:
    return float(item.get("numero_parcelas", 0)) * float(item.get("valor_parcela", 0))


# ---------- sidebar ----------
st.sidebar.title("💍 Planejador de Casamento")
pagina = st.sidebar.radio(
    "Navegação",
    ["Página inicial", "Checklist", "Gastos"],
)

st.sidebar.markdown("---")
st.sidebar.caption("Feito em Streamlit, direto ao ponto e sem firula.")


# ---------- PAGE: INICIAL ----------
if pagina == "Página inicial":
    st.title("Página inicial")
    st.write("Uma área livre para você ir adicionando os detalhes do casamento do seu jeito.")

    with st.form("form_detalhe", clear_on_submit=True):
        st.subheader("Adicionar detalhe")
        nome = st.text_input("Nome do detalhe")
        descricao = st.text_area("Descrição do detalhe", height=120)
        submitted = st.form_submit_button("Adicionar")

        if submitted:
            if not nome.strip():
                st.error("Preencha o nome do detalhe.")
            else:
                st.session_state.db["detalhes"].append(
                    {
                        "id": next_id(st.session_state.db["detalhes"]),
                        "nome": nome.strip(),
                        "descricao": descricao.strip(),
                        "criado_em": datetime.now().isoformat(),
                    }
                )
                persist()
                st.success("Detalhe adicionado.")
                st.rerun()

    st.markdown("---")
    st.subheader("Seus detalhes")

    detalhes = st.session_state.db["detalhes"]
    if not detalhes:
        st.info("Ainda não tem nada aqui. Bora começar a montar esse caos organizado.")
    else:
        for detalhe in detalhes:
            with st.expander(detalhe["nome"], expanded=False):
                st.write(detalhe.get("descricao") or "Sem descrição.")
                if st.button("Excluir detalhe", key=f"del_detalhe_{detalhe['id']}"):
                    st.session_state.db["detalhes"] = [
                        d for d in st.session_state.db["detalhes"] if d["id"] != detalhe["id"]
                    ]
                    persist()
                    st.rerun()

# ---------- PAGE: CHECKLIST ----------
elif pagina == "Checklist":
    st.title("Checklist")
    st.write("Aqui você organiza o macro e o micro. Tipo casamento com governança, não no grito.")

    col1, col2 = st.columns([1, 1])

    with col1:
        with st.form("form_macro", clear_on_submit=True):
            st.subheader("Adicionar macro")
            macro_nome = st.text_input("Nome da categoria macro", placeholder="Ex.: Alimentação")
            add_macro = st.form_submit_button("Adicionar macro")
            if add_macro:
                if not macro_nome.strip():
                    st.error("Digite o nome da categoria.")
                else:
                    st.session_state.db["tarefas"].append(
                        {
                            "id": next_id(st.session_state.db["tarefas"]),
                            "macro": macro_nome.strip(),
                            "micro": [],
                        }
                    )
                    persist()
                    st.success("Macro adicionada.")
                    st.rerun()

    with col2:
        macros = st.session_state.db["tarefas"]
        opcoes = {f"{item['macro']} (ID {item['id']})": item["id"] for item in macros}
        with st.form("form_micro", clear_on_submit=True):
            st.subheader("Adicionar micro")
            macro_escolhido = st.selectbox(
                "Escolha a categoria macro",
                options=list(opcoes.keys()) if opcoes else ["Nenhuma categoria cadastrada"],
                disabled=not opcoes,
            )
            micro_nome = st.text_input("Nome do item micro", placeholder="Ex.: Doces")
            add_micro = st.form_submit_button("Adicionar micro")

            if add_micro:
                if not opcoes:
                    st.error("Cadastre uma macro antes.")
                elif not micro_nome.strip():
                    st.error("Digite o nome do item micro.")
                else:
                    macro_id = opcoes[macro_escolhido]
                    for item in st.session_state.db["tarefas"]:
                        if item["id"] == macro_id:
                            item["micro"].append(
                                {
                                    "id": next_id(item["micro"]),
                                    "nome": micro_nome.strip(),
                                    "feito": False,
                                }
                            )
                            break
                    persist()
                    st.success("Micro adicionado.")
                    st.rerun()

    st.markdown("---")
    st.subheader("Sua estrutura")

    if not st.session_state.db["tarefas"]:
        st.info("Nenhuma categoria cadastrada ainda.")
    else:
        for macro in st.session_state.db["tarefas"]:
            with st.container(border=True):
                col_a, col_b = st.columns([4, 1])
                with col_a:
                    st.markdown(f"### {macro['macro'].upper()}")
                with col_b:
                    if st.button("Excluir macro", key=f"del_macro_{macro['id']}"):
                        st.session_state.db["tarefas"] = [
                            t for t in st.session_state.db["tarefas"] if t["id"] != macro["id"]
                        ]
                        persist()
                        st.rerun()

                if not macro["micro"]:
                    st.caption("Sem itens micro ainda.")
                else:
                    for micro in macro["micro"]:
                        c1, c2, c3 = st.columns([0.6, 5, 1])
                        with c1:
                            novo_status = st.checkbox(
                                "",
                                value=micro.get("feito", False),
                                key=f"check_{macro['id']}_{micro['id']}",
                            )
                            if novo_status != micro.get("feito", False):
                                micro["feito"] = novo_status
                                persist()
                        with c2:
                            if micro.get("feito"):
                                st.markdown(f"~~{micro['nome']}~~")
                            else:
                                st.write(f"> {micro['nome']}")
                        with c3:
                            if st.button("🗑️", key=f"del_micro_{macro['id']}_{micro['id']}"):
                                macro["micro"] = [m for m in macro["micro"] if m["id"] != micro["id"]]
                                persist()
                                st.rerun()

# ---------- PAGE: GASTOS ----------
else:
    st.title("Gastos")

    total_geral = sum(parcela_total(item) for item in st.session_state.db["gastos"])
    st.metric("Soma total planejada", moeda(total_geral))

    with st.form("form_gasto", clear_on_submit=True):
        st.subheader("Adicionar gasto")
        col1, col2 = st.columns(2)
        with col1:
            nome_gasto = st.text_input("Nome do gasto", placeholder="Ex.: Buffet")
            numero_parcelas = st.number_input("Número de parcelas", min_value=1, step=1, value=1)
        with col2:
            valor_parcela = st.number_input("Valor da parcela", min_value=0.0, step=50.0, format="%.2f")
            data_vencimento = st.date_input("Data de vencimento da 1ª parcela", value=date.today())

        descricao_gasto = st.text_area("Observações", placeholder="Opcional", height=100)
        add_gasto = st.form_submit_button("Adicionar gasto")

        if add_gasto:
            if not nome_gasto.strip():
                st.error("Preencha o nome do gasto.")
            else:
                st.session_state.db["gastos"].append(
                    {
                        "id": next_id(st.session_state.db["gastos"]),
                        "nome": nome_gasto.strip(),
                        "numero_parcelas": int(numero_parcelas),
                        "valor_parcela": float(valor_parcela),
                        "data_vencimento": str(data_vencimento),
                        "descricao": descricao_gasto.strip(),
                    }
                )
                persist()
                st.success("Gasto adicionado.")
                st.rerun()

    st.markdown("---")
    st.subheader("Resumo dos gastos")

    gastos = st.session_state.db["gastos"]
    if not gastos:
        st.info("Nenhum gasto cadastrado ainda.")
    else:
        gastos_ordenados = sorted(gastos, key=lambda x: x.get("nome", "").lower())
        for gasto in gastos_ordenados:
            resumo = f"{gasto['nome']} • {moeda(parcela_total(gasto))}"
            with st.expander(resumo, expanded=False):
                c1, c2 = st.columns(2)
                with c1:
                    st.write(f"**Nome do gasto:** {gasto['nome']}")
                    st.write(f"**Número de parcelas:** {gasto['numero_parcelas']}")
                    st.write(f"**Valor de cada parcela:** {moeda(float(gasto['valor_parcela']))}")
                with c2:
                    st.write(f"**Total do gasto:** {moeda(parcela_total(gasto))}")
                    st.write(f"**1º vencimento:** {gasto['data_vencimento']}")
                    st.write(f"**Observações:** {gasto.get('descricao') or 'Sem observações.'}")

                if st.button("Excluir gasto", key=f"del_gasto_{gasto['id']}"):
                    st.session_state.db["gastos"] = [
                        g for g in st.session_state.db["gastos"] if g["id"] != gasto["id"]
                    ]
                    persist()
                    st.rerun()
