import json
import math
import uuid
from pathlib import Path
import flet as ft
import flet_charts as fch

DATA_FILE = Path("progresso_poupanca.json")


def fmt_brl(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def carregar_dados() -> dict:
    """Lê os planejamentos salvos. Se for o formato antigo (plano único), migra automaticamente."""
    if not DATA_FILE.exists():
        return {"planos": []}
    try:
        dados = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        if "planos" in dados and isinstance(dados["planos"], list):
            return dados
        if "meta_max" in dados:
            meta_max = int(dados.get("meta_max", 200))
            marcados = [int(x) for x in dados.get("marcados", []) if 1 <= int(x) <= meta_max]
            return {
                "planos": [
                    {
                        "id": str(uuid.uuid4()),
                        "nome": f"1 a {meta_max}",
                        "meta_max": meta_max,
                        "marcados": sorted(marcados),
                    }
                ]
            }
    except Exception:
        pass
    return {"planos": []}


def salvar_dados(dados: dict) -> None:
    DATA_FILE.write_text(
        json.dumps(dados, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def criar_card_planejamento(meta_total: int, meta_max: int) -> ft.Container:
    """Painel expansível com sugestões de divisão dos depósitos em 6 meses (181 dias)."""
    dias_6m = 181
    semanas_6m = 26
    quinzenas_6m = 12
    meses_6m = 6

    media_dia = meta_total / dias_6m
    media_semana = meta_total / semanas_6m
    media_quinzena = meta_total / quinzenas_6m
    media_mes = meta_total / meses_6m

    dep_por_semana = math.ceil(meta_max / semanas_6m)
    dep_por_quinzena = math.ceil(meta_max / quinzenas_6m)
    dep_por_mes = math.ceil(meta_max / meses_6m)

    valor_par_gauss = meta_max + 1
    pares_gauss = meta_max // 2
    dias_folga_pares = max(0, dias_6m - pares_gauss)

    itens_plano = [
        (
            "Por Dia",
            ft.Icons.TODAY,
            f"Média de {fmt_brl(media_dia)}/dia (em 181 dias). "
            f"Se fizer 2 depósitos/dia usando pares de Gauss ({valor_par_gauss} = 1+{meta_max}), "
            f"você fecha em {pares_gauss} dias e ganha {dias_folga_pares} dias sem depositar."
            if meta_max % 2 == 0
            else f"Média de {fmt_brl(media_dia)}/dia (em 181 dias). "
                 f"Cerca de 1 depósito por dia até fechar os {meta_max} itens.",
        ),
        (
            "Por Semana",
            ft.Icons.DATE_RANGE,
            f"Média de {fmt_brl(media_semana)}/semana ({semanas_6m} semanas). "
            f"Equivale a marcar cerca de {dep_por_semana} números por semana "
            f"(ex.: intercalando valores altos e baixos).",
        ),
        (
            "Quinzenalmente",
            ft.Icons.CALENDAR_VIEW_WEEK,
            f"Média de {fmt_brl(media_quinzena)}/quinzena ({quinzenas_6m} quinzenas). "
            f"Equivale a marcar cerca de {dep_por_quinzena} números a cada 15 dias — "
            f"ótimo para quem recebe no dia 5 e no dia 20.",
        ),
        (
            "Por Mês",
            ft.Icons.CALENDAR_MONTH,
            f"Média de {fmt_brl(media_mes)}/mês ({meses_6m} meses). "
            f"Equivale a marcar cerca de {dep_por_mes} números por mês "
            f"de uma só vez (ou dividir em metas menores dentro do mês).",
        ),
    ]

    linhas = []
    for titulo, icone, descricao in itens_plano:
        linhas.append(
            ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Icon(icone, color=ft.Colors.TEAL_700, size=22),
                        ft.Column(
                            controls=[
                                ft.Text(titulo, size=14, weight=ft.FontWeight.BOLD, color=ft.Colors.TEAL_900),
                                ft.Text(descricao, size=12, color=ft.Colors.BLUE_GREY_800),
                            ],
                            spacing=2,
                            expand=True,
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.START,
                    spacing=10,
                ),
                padding=10,
                border_radius=8,
                bgcolor=ft.Colors.BLUE_GREY_50,
            )
        )

    tile = ft.ExpansionTile(
        title=ft.Text("Como planejar seus depósitos (6 meses)", size=14, weight=ft.FontWeight.W_600),
        subtitle=ft.Text("Toque para ver opções por dia, semana, quinzena ou mês", size=12, color=ft.Colors.BLUE_GREY_600),
        leading=ft.Icon(ft.Icons.LIGHTBULB_OUTLINE, color=ft.Colors.TEAL_700),
        controls_padding=ft.Padding.only(left=8, right=8, bottom=12),
        controls=[
            ft.Column(
                controls=[
                    *linhas,
                    ft.Text(
                        f"Dica: você pode escolher os números livremente. Somar o menor disponível "
                        f"com o maior ({valor_par_gauss}) ajuda a manter o esforço equilibrado.",
                        size=11,
                        italic=True,
                        color=ft.Colors.BLUE_GREY_600,
                    ),
                ],
                spacing=8,
            )
        ],
    )

    return ft.Container(
        content=tile,
        border=ft.Border.all(1, ft.Colors.BLUE_GREY_100),
        border_radius=10,
        bgcolor=ft.Colors.WHITE,
    )


def criar_conteudo_aba(
    plano: dict,
    page: ft.Page,
    ao_salvar,
    ao_excluir,
) -> ft.Column:
    """Constrói toda a interface de um planejamento individual."""
    meta_max = int(plano["meta_max"])
    meta_total = meta_max * (meta_max + 1) // 2
    marcados = set(plano.get("marcados", []))

    txt_acumulado = ft.Text(size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.TEAL_900)
    txt_restante = ft.Text(size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_GREY_800)
    txt_progresso = ft.Text(size=14, color=ft.Colors.BLUE_GREY_700)
    barra_progresso = ft.ProgressBar(value=0, color=ft.Colors.GREEN_700, bgcolor=ft.Colors.BLUE_GREY_100, height=10)

    chart = fch.LineChart(
        data_series=[],
        border=ft.Border.all(1, ft.Colors.BLUE_GREY_200),
        left_axis=fch.ChartAxis(
            label_size=56,
            title=ft.Text("Acumulado (R$)", size=12),
            title_size=24,
        ),
        bottom_axis=fch.ChartAxis(
            label_size=28,
            title=ft.Text("Depósitos marcados (ordem)", size=12),
            title_size=24,
        ),
        tooltip=fch.LineChartTooltip(
            bgcolor=ft.Colors.with_opacity(0.85, ft.Colors.BLUE_GREY_900),
        ),
        min_y=0,
        max_y=meta_total,
        min_x=0,
        max_x=max(meta_max, 10),
        expand=True,
        height=240,
    )

    botoes: dict[int, ft.Button] = {}

    def atualizar_grafico():
        pontos_previsto = []
        soma_prev = 0
        for i in range(1, meta_max + 1):
            soma_prev += i
            pontos_previsto.append(fch.LineChartDataPoint(i, soma_prev))

        pontos_real = [fch.LineChartDataPoint(0, 0)]
        soma_real = 0
        for idx, valor in enumerate(sorted(marcados), start=1):
            soma_real += valor
            pontos_real.append(fch.LineChartDataPoint(idx, soma_real))

        chart.data_series = [
            fch.LineChartData(
                points=pontos_previsto,
                stroke_width=2,
                color=ft.Colors.BLUE_GREY_300,
                dash_pattern=[6, 4],
                curved=False,
            ),
            fch.LineChartData(
                points=pontos_real,
                stroke_width=3,
                color=ft.Colors.GREEN_700,
                curved=False,
                below_line_bgcolor=ft.Colors.with_opacity(0.15, ft.Colors.GREEN_700),
            ),
        ]

    def atualizar_resumo():
        total_acumulado = sum(marcados)
        falta = meta_total - total_acumulado
        pct = total_acumulado / meta_total if meta_total else 0

        txt_acumulado.value = fmt_brl(total_acumulado)
        txt_restante.value = fmt_brl(falta)
        txt_progresso.value = f"{len(marcados)} / {meta_max} itens marcados ({pct * 100:.1f}%)"
        barra_progresso.value = pct
        atualizar_grafico()

    def estilizar_botao(btn: ft.Button, numero: int):
        ativo = numero in marcados
        btn.style = ft.ButtonStyle(
            bgcolor=ft.Colors.GREEN_700 if ativo else ft.Colors.BLUE_GREY_50,
            color=ft.Colors.WHITE if ativo else ft.Colors.BLUE_GREY_900,
            shape=ft.RoundedRectangleBorder(radius=8),
            padding=ft.Padding.symmetric(vertical=10, horizontal=4),
        )

    def alternar_numero(e):
        numero = e.control.data
        if numero in marcados:
            marcados.remove(numero)
        else:
            marcados.add(numero)
        plano["marcados"] = sorted(marcados)
        ao_salvar()
        estilizar_botao(botoes[numero], numero)
        atualizar_resumo()
        page.update()

    def limpar_tudo(e):
        marcados.clear()
        plano["marcados"] = []
        ao_salvar()
        for num, btn in botoes.items():
            estilizar_botao(btn, num)
        atualizar_resumo()
        page.update()

    grade = ft.ResponsiveRow(spacing=8, run_spacing=8)
    for n in range(1, meta_max + 1):
        btn = ft.Button(
            content=str(n),
            data=n,
            on_click=alternar_numero,
            expand=True,
        )
        estilizar_botao(btn, n)
        botoes[n] = btn
        grade.controls.append(ft.Container(content=btn, col={"xs": 3, "sm": 2, "md": 1}))

    atualizar_resumo()

    return ft.Column(
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        controls=[
            ft.Row(
                controls=[
                    ft.Column(
                        controls=[
                            ft.Text(
                                f"{plano['nome']} (1 a {meta_max})",
                                size=20,
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.TEAL_900,
                            ),
                            ft.Text(
                                f"Meta total: {fmt_brl(meta_total)}",
                                size=14,
                                color=ft.Colors.BLUE_GREY_600,
                            ),
                        ],
                        expand=True,
                    ),
                    ft.TextButton("Zerar", icon=ft.Icons.REFRESH, on_click=limpar_tudo),
                    ft.IconButton(
                        icon=ft.Icons.DELETE_OUTLINE,
                        icon_color=ft.Colors.RED_600,
                        tooltip="Excluir este planejamento",
                        on_click=lambda _: ao_excluir(plano["id"]),
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            ft.ResponsiveRow(
                controls=[
                    ft.Container(
                        content=ft.Column([ft.Text("Total Acumulado", size=12, color=ft.Colors.BLUE_GREY_600), txt_acumulado]),
                        padding=14,
                        bgcolor=ft.Colors.TEAL_50,
                        border_radius=10,
                        col={"xs": 6, "md": 4},
                    ),
                    ft.Container(
                        content=ft.Column([ft.Text("Falta Guardar", size=12, color=ft.Colors.BLUE_GREY_600), txt_restante]),
                        padding=14,
                        bgcolor=ft.Colors.BLUE_GREY_50,
                        border_radius=10,
                        col={"xs": 6, "md": 4},
                    ),
                ],
                spacing=10,
            ),
            ft.Container(
                content=ft.Column([txt_progresso, barra_progresso], spacing=6),
                padding=ft.Padding.symmetric(vertical=8),
            ),
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text("Evolução do Acumulado (verde = real, tracejado = previsto)", size=13, weight=ft.FontWeight.W_600),
                        chart,
                    ],
                    spacing=8,
                ),
                padding=12,
                border=ft.Border.all(1, ft.Colors.BLUE_GREY_100),
                border_radius=10,
                bgcolor=ft.Colors.WHITE,
            ),
            criar_card_planejamento(meta_total, meta_max),
            ft.Divider(height=20),
            ft.Text("Toque nos valores para marcar como guardados:", size=14, weight=ft.FontWeight.W_600),
            grade,
            ft.Container(height=24),
        ],
    )


def main(page: ft.Page):
    page.title = "Poupança Progressiva"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = ft.Colors.WHITE
    page.padding = 0

    dados = carregar_dados()
    container_principal = ft.Container(expand=True)

    def salvar():
        salvar_dados(dados)

    def excluir_plano(plano_id: str):
        dados["planos"] = [p for p in dados["planos"] if p["id"] != plano_id]
        salvar()
        renderizar_abas()

    def abrir_dialogo_novo_plano(primeiro_acesso: bool = False):
        campo_nome = ft.TextField(
            label="Nome do planejamento",
            hint_text="Ex.: Viagem, Reserva, PC novo...",
            autofocus=True,
        )
        campo_max = ft.TextField(
            label="Valor máximo da PA (1 até N)",
            hint_text="Ex.: 100, 200, 500",
            value="200",
            keyboard_type=ft.KeyboardType.NUMBER,
        )
        txt_erro = ft.Text("", color=ft.Colors.RED_600, size=12)

        def definir_atalho(valor: int):
            campo_max.value = str(valor)
            if not campo_nome.value:
                campo_nome.value = f"1 a {valor}"
            page.update()

        def confirmar(e):
            texto_max = (campo_max.value or "").strip()
            if not texto_max.isdigit() or int(texto_max) < 1 or int(texto_max) > 1000:
                txt_erro.value = "Informe um número inteiro entre 1 e 1000."
                page.update()
                return

            meta_max = int(texto_max)
            nome = (campo_nome.value or "").strip() or f"1 a {meta_max}"

            novo_plano = {
                "id": str(uuid.uuid4()),
                "nome": nome,
                "meta_max": meta_max,
                "marcados": [],
            }
            dados["planos"].append(novo_plano)
            salvar()
            dialogo.open = False
            renderizar_abas(selecionar_ultimo=True)
            page.update()

        def cancelar(e):
            dialogo.open = False
            page.update()

        acoes = [ft.Button("Criar planejamento", on_click=confirmar)]
        if not primeiro_acesso:
            acoes.insert(0, ft.TextButton("Cancelar", on_click=cancelar))

        dialogo = ft.AlertDialog(
            modal=primeiro_acesso,
            title=ft.Text(
                "Configure seu primeiro planejamento" if primeiro_acesso else "Novo planejamento"
            ),
            content=ft.Column(
                tight=True,
                spacing=10,
                controls=[
                    ft.Text(
                        "Escolha até qual número você quer juntar (cada número equivale ao valor em R$):",
                        size=13,
                        color=ft.Colors.BLUE_GREY_700,
                    ),
                    campo_nome,
                    campo_max,
                    ft.Row(
                        controls=[
                            ft.OutlinedButton("1 a 100", on_click=lambda _: definir_atalho(100)),
                            ft.OutlinedButton("1 a 200", on_click=lambda _: definir_atalho(200)),
                            ft.OutlinedButton("1 a 500", on_click=lambda _: definir_atalho(500)),
                        ],
                        wrap=True,
                    ),
                    txt_erro,
                ],
            ),
            actions=acoes,
            actions_alignment=ft.MainAxisAlignment.END,
        )
        page.overlay.append(dialogo)
        dialogo.open = True
        page.update()

    def renderizar_abas(selecionar_ultimo: bool = False):
        if not dados["planos"]:
            container_principal.content = ft.Container(
                expand=True,
                alignment=ft.Alignment.CENTER,
                padding=24,
                content=ft.Column(
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=16,
                    controls=[
                        ft.Icon(
                            ft.Icons.SAVINGS_OUTLINED,
                            size=72,
                            color=ft.Colors.TEAL_700,
                        ),
                        ft.Text(
                            "Bem-vindo ao Poupança Progressiva!",
                            size=22,
                            weight=ft.FontWeight.BOLD,
                            color=ft.Colors.TEAL_900,
                            text_align=ft.TextAlign.CENTER,
                        ),
                        ft.Text(
                            "Crie seu primeiro desafio de economia (ex.: 1 a 100, 1 a 200 ou um valor personalizado) e acompanhe sua evolução com gráficos e dicas de planejamento.",
                            size=14,
                            color=ft.Colors.BLUE_GREY_700,
                            text_align=ft.TextAlign.CENTER,
                        ),
                        ft.Container(height=8),
                        ft.Button(
                            "Criar primeiro planejamento",
                            icon=ft.Icons.ADD,
                            on_click=lambda _: abrir_dialogo_novo_plano(primeiro_acesso=False),
                        ),
                    ],
                ),
            )
            page.update()
            return

        abas = [
            ft.Tab(label=plano["nome"])
            for plano in dados["planos"]
        ]
        conteudos = [
            ft.Container(
                padding=ft.Padding.only(top=12),
                expand=True,
                content=criar_conteudo_aba(
                    plano=plano,
                    page=page,
                    ao_salvar=salvar,
                    ao_excluir=excluir_plano,
                ),
            )
            for plano in dados["planos"]
        ]

        idx_inicial = len(abas) - 1 if selecionar_ultimo else 0
        container_principal.content = ft.Tabs(
            selected_index=idx_inicial,
            length=len(abas),
            animation_duration=200,
            expand=True,
            content=ft.Column(
                expand=True,
                controls=[
                    ft.TabBar(tabs=abas, scrollable=True),
                    ft.TabBarView(controls=conteudos, expand=True),
                ],
            ),
        )
        page.update()

    page.bgcolor = ft.Colors.WHITE

    cabecalho = ft.Row(
        controls=[
            ft.Text(
                "Meus Planejamentos",
                size=22,
                weight=ft.FontWeight.BOLD,
                color=ft.Colors.TEAL_900,
            ),
            ft.Button(
                "Novo plano",
                icon=ft.Icons.ADD,
                on_click=lambda _: abrir_dialogo_novo_plano(primeiro_acesso=False),
            ),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )

    page.add(
        ft.SafeArea(
            expand=True,
            content=ft.Container(
                expand=True,
                bgcolor=ft.Colors.WHITE,
                padding=ft.Padding.symmetric(horizontal=16, vertical=10),
                content=ft.Column(
                    expand=True,
                    controls=[
                        cabecalho,
                        container_principal,
                    ],
                ),
            ),
        )
    )

    renderizar_abas()


if __name__ == "__main__":
    ft.run(main)