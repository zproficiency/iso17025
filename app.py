import streamlit as st
import pandas as pd
from datetime import date, datetime

st.set_page_config(
    page_title="Z-Proficiency | Gestão de Consultorias",
    page_icon="🔬",
    layout="wide",
)

st.markdown(
    """
    <style>
        .main { background-color: #f8fafc; }
        .metric-card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 8px;
        }
        .pill {
            display: inline-block;
            border-radius: 9999px;
            padding: 2px 10px;
            font-size: 12px;
            font-weight: 600;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------- Dados iniciais ----------
def inicializar_estado() -> None:
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "usuario" not in st.session_state:
        st.session_state.usuario = None
    if "papel" not in st.session_state:
        st.session_state.papel = None

    if "consultorias" not in st.session_state:
        st.session_state.consultorias = [
            {
                "id": 1,
                "cliente": "Fábrica Cat. de Fixadores",
                "responsavel": "Rodrigo",
                "norma": "ISO/IEC 17025:2017",
                "fase": "Implementação",
                "progresso": 65,
                "inicio": "2026-01-10",
                "fim": "2026-05-30",
                "risco": "Médio",
            },
            {
                "id": 2,
                "cliente": "Soma Angol - Luanda",
                "responsavel": "Carla",
                "norma": "Metrologia Clássica",
                "fase": "Diagnóstico",
                "progresso": 20,
                "inicio": "2026-02-05",
                "fim": "2026-07-10",
                "risco": "Alto",
            },
        ]

    if "tarefas" not in st.session_state:
        st.session_state.tarefas = [
            {
                "consultoria_id": 1,
                "acao": "Mapear processos críticos do laboratório",
                "owner": "Consultor",
                "prazo": "2026-02-20",
                "status": "Concluída",
                "what": "Mapeamento SIPOC e fluxo de ensaios",
                "why": "Atender 7.1 e reduzir gargalos",
                "where": "Laboratório central",
            },
            {
                "consultoria_id": 1,
                "acao": "Treinamento de incerteza de medição",
                "owner": "Cliente",
                "prazo": "2026-03-05",
                "status": "Em andamento",
                "what": "Capacitação para equipe técnica",
                "why": "Atender requisito 7.6",
                "where": "Sala de treinamento",
            },
            {
                "consultoria_id": 1,
                "acao": "Calibração anual dos padrões",
                "owner": "Cliente",
                "prazo": "2026-02-18",
                "status": "Atrasada",
                "what": "Calibração rastreável RBC",
                "why": "Atender requisito 6.5",
                "where": "Fornecedor externo homologado",
            },
            {
                "consultoria_id": 2,
                "acao": "Gap analysis inicial",
                "owner": "Consultor",
                "prazo": "2026-02-28",
                "status": "Em andamento",
                "what": "Avaliação de aderência seção 4 a 8",
                "why": "Gerar baseline do projeto",
                "where": "Unidade Luanda",
            },
        ]

    if "requisitos" not in st.session_state:
        st.session_state.requisitos = {
            "4. Requisitos Gerais": ["Imparcialidade (4.1)", "Confidencialidade (4.2)"],
            "6. Requisitos de Recursos": [
                "Competência de Pessoal (6.2)",
                "Equipamentos (6.4)",
                "Rastreabilidade Metrológica (6.5)",
            ],
            "7. Requisitos de Processo": [
                "Validação de Métodos (7.2)",
                "Incerteza (7.6)",
                "Relato de Resultados (7.8)",
            ],
            "8. Sistema de Gestão": ["Ações Corretivas (8.7)", "Auditorias Internas (8.8)"],
        }


def autenticar(login: str, senha: str):
    usuarios = {
        "rodrigo": {"senha": "123", "papel": "admin", "cliente": None},
        "carla": {"senha": "123", "papel": "consultor", "cliente": None},
        "cliente": {"senha": "123", "papel": "cliente", "cliente": "Fábrica Cat. de Fixadores"},
    }
    user = usuarios.get(login)
    if user and user["senha"] == senha:
        st.session_state.logged_in = True
        st.session_state.usuario = login
        st.session_state.papel = user["papel"]
        st.session_state.cliente_nome = user["cliente"]
        st.rerun()
    st.error("Credenciais inválidas.")


def badge_risco(nivel: str) -> str:
    if nivel == "Alto":
        return "<span class='pill' style='background:#fee2e2;color:#991b1b'>ALTO</span>"
    if nivel == "Médio":
        return "<span class='pill' style='background:#fef3c7;color:#92400e'>MÉDIO</span>"
    return "<span class='pill' style='background:#dcfce7;color:#166534'>BAIXO</span>"


def tela_login() -> None:
    _, col, _ = st.columns([1, 1.4, 1])
    with col:
        st.title("🔐 Z-Proficiency")
        st.caption("Sistema de controle de consultorias, tarefas e requisitos.")
        with st.form("form_login"):
            login = st.text_input("Usuário")
            senha = st.text_input("Senha", type="password")
            enviar = st.form_submit_button("Entrar")
            if enviar:
                autenticar(login, senha)
        st.info("Perfis de demonstração: rodrigo/123, carla/123, cliente/123")


def render_metricas(df_consultorias: pd.DataFrame, df_tarefas: pd.DataFrame) -> None:
    ativas = len(df_consultorias)
    progresso_medio = round(df_consultorias["progresso"].mean(), 1) if ativas else 0
    atrasadas = len(df_tarefas[df_tarefas["status"] == "Atrasada"])
    concluidas = len(df_tarefas[df_tarefas["status"] == "Concluída"])

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Consultorias ativas", ativas)
    c2.metric("Progresso médio", f"{progresso_medio}%")
    c3.metric("Tarefas atrasadas", atrasadas)
    c4.metric("Tarefas concluídas", concluidas)


def painel_admin_ou_consultor() -> None:
    st.title("📊 Painel Gerencial | Z-Proficiency")

    df_consultorias = pd.DataFrame(st.session_state.consultorias)
    df_tarefas = pd.DataFrame(st.session_state.tarefas)
    render_metricas(df_consultorias, df_tarefas)

    aba1, aba2, aba3, aba4 = st.tabs(
        [
            "Consultorias",
            "Plano de Ação (5W2H)",
            "Checklist ISO 17025",
            "Visão Financeira",
        ]
    )

    with aba1:
        st.subheader("Carteira de Consultorias")
        filtro_fase = st.multiselect("Filtrar fase", sorted(df_consultorias["fase"].unique()))
        view = df_consultorias.copy()
        if filtro_fase:
            view = view[view["fase"].isin(filtro_fase)]
        st.dataframe(view, use_container_width=True, hide_index=True)

        with st.expander("➕ Cadastrar nova consultoria"):
            with st.form("nova_consultoria"):
                cliente = st.text_input("Cliente")
                norma = st.text_input("Norma", value="ISO/IEC 17025:2017")
                responsavel = st.text_input("Responsável")
                fase = st.selectbox("Fase", ["Diagnóstico", "Implementação", "Auditoria Interna", "Encerramento"])
                risco = st.selectbox("Risco", ["Baixo", "Médio", "Alto"])
                data_inicio = st.date_input("Início", value=date.today())
                data_fim = st.date_input("Fim", value=date.today())
                salvar = st.form_submit_button("Salvar")
                if salvar and cliente.strip():
                    novo_id = max(c["id"] for c in st.session_state.consultorias) + 1
                    st.session_state.consultorias.append(
                        {
                            "id": novo_id,
                            "cliente": cliente,
                            "responsavel": responsavel or "A definir",
                            "norma": norma,
                            "fase": fase,
                            "progresso": 0,
                            "inicio": str(data_inicio),
                            "fim": str(data_fim),
                            "risco": risco,
                        }
                    )
                    st.success("Consultoria cadastrada com sucesso.")

        st.markdown("### Mapa de Risco")
        for _, row in view.iterrows():
            st.markdown(f"- **{row['cliente']}** • {row['fase']} • {badge_risco(row['risco'])}", unsafe_allow_html=True)

    with aba2:
        st.subheader("Gestão detalhada das tarefas")
        cliente_sel = st.selectbox("Cliente", df_consultorias["cliente"].tolist())
        consultoria_id = int(df_consultorias[df_consultorias["cliente"] == cliente_sel]["id"].iloc[0])
        tarefas_cliente = df_tarefas[df_tarefas["consultoria_id"] == consultoria_id]
        st.dataframe(tarefas_cliente, use_container_width=True, hide_index=True)

        colA, colB = st.columns(2)
        with colA:
            st.markdown("#### Nova tarefa 5W2H")
            with st.form("nova_tarefa"):
                acao = st.text_input("What (ação)")
                why = st.text_input("Why (motivo)")
                where = st.text_input("Where (local)")
                owner = st.selectbox("Who (responsável)", ["Consultor", "Cliente", "Qualidade"])
                prazo = st.date_input("When (prazo)", value=date.today())
                status = st.selectbox("Status", ["Pendente", "Em andamento", "Concluída", "Atrasada"])
                add = st.form_submit_button("Adicionar tarefa")
                if add and acao.strip():
                    st.session_state.tarefas.append(
                        {
                            "consultoria_id": consultoria_id,
                            "acao": acao,
                            "owner": owner,
                            "prazo": str(prazo),
                            "status": status,
                            "what": acao,
                            "why": why,
                            "where": where,
                        }
                    )
                    st.success("Tarefa adicionada.")

        with colB:
            st.markdown("#### Indicadores por status")
            if not tarefas_cliente.empty:
                status_count = tarefas_cliente["status"].value_counts()
                st.bar_chart(status_count)
            else:
                st.info("Sem tarefas para este cliente.")

    with aba3:
        st.subheader("Checklist técnico por requisito")
        pontos = 0
        total = sum(len(i) for i in st.session_state.requisitos.values())

        c1, c2 = st.columns([2, 1])
        with c1:
            for secao, itens in st.session_state.requisitos.items():
                st.write(f"**{secao}**")
                for item in itens:
                    if st.checkbox(item, key=f"req_{secao}_{item}"):
                        pontos += 1

        with c2:
            perc = (pontos / total) * 100 if total else 0
            st.metric("Conformidade", f"{perc:.1f}%")
            st.progress(perc / 100)
            if st.button("💾 Registrar evolução"):
                st.success(f"Evolução registrada em {datetime.now().strftime('%d/%m/%Y %H:%M')}")

    with aba4:
        st.subheader("Financeiro (visão executiva)")
        receita = pd.DataFrame(
            [
                {"Mês": "Jan", "Receita": 18500},
                {"Mês": "Fev", "Receita": 22400},
                {"Mês": "Mar", "Receita": 19800},
                {"Mês": "Abr", "Receita": 25400},
            ]
        )
        st.line_chart(receita.set_index("Mês"))
        st.caption("Pronto para integração com ERP/Conta Azul via API.")


def area_cliente() -> None:
    cliente = st.session_state.get("cliente_nome", "Cliente")
    st.title(f"🚀 Portal do Cliente | {cliente}")

    df_consultorias = pd.DataFrame(st.session_state.consultorias)
    df_tarefas = pd.DataFrame(st.session_state.tarefas)
    projeto = df_consultorias[df_consultorias["cliente"] == cliente].iloc[0]
    tarefas_cliente = df_tarefas[df_tarefas["consultoria_id"] == projeto["id"]]

    c1, c2 = st.columns([2, 1])
    with c1:
        st.subheader("Progresso da consultoria")
        st.progress(projeto["progresso"] / 100)
        st.write(f"Sua organização está em **{projeto['fase']}** com **{projeto['progresso']}%** de avanço.")

        st.subheader("Próximas ações")
        st.table(tarefas_cliente[["acao", "prazo", "status", "owner"]])

    with c2:
        st.subheader("Documentos e evidências")
        st.file_uploader("Envie certificados, POPs, instruções e registros", accept_multiple_files=True)
        st.button("Solicitar reunião de alinhamento")


def main() -> None:
    inicializar_estado()

    if not st.session_state.logged_in:
        tela_login()
        return

    st.sidebar.title("Z-Proficiency")
    st.sidebar.write(f"Usuário: **{st.session_state.usuario}**")
    st.sidebar.write(f"Perfil: **{st.session_state.papel.upper()}**")

    if st.sidebar.button("Sair"):
        st.session_state.logged_in = False
        st.rerun()

    if st.session_state.papel in ["admin", "consultor"]:
        painel_admin_ou_consultor()
    else:
        area_cliente()


if __name__ == "__main__":
    main()
