# Poupança Progressiva

Aplicativo gratuito, de código aberto e **100% offline** desenvolvido em **Python com Flet** para ajudar na organização financeira seguindo uma **Progressão Aritmética (PA)**.

Escolha um valor limite ($N$), marque cada depósito conforme guarda o dinheiro e acompanhe sua evolução em tempo real com gráficos, resumos e dicas de planejamento.

---

## Como funciona a fórmula de PA?

No método, você escolhe um número limite ($N$) — por exemplo, de 1 a 100, 1 a 200 ou qualquer valor entre 1 e 1000 — onde cada número equivale ao valor em dinheiro ($R\$$) que você vai guardar.

O total acumulado ao final do desafio é calculado automaticamente pela fórmula da soma de uma Progressão Aritmética (atribuída a Carl Friedrich Gauss):

$$\text{Soma} = \frac{n \cdot (n + 1)}{2}$$

### Exemplos práticos
| Desafio | Pares de Gauss | Total Acumulado |
| :--- | :--- | :--- |
| **1 a 100** | 50 pares de 101 | **R$ 5.050,00** |
| **1 a 200** | 100 pares de 201 | **R$ 20.100,00** |
| **1 a 500** | 250 pares de 501 | **R$ 125.250,00** |

---

## Principais Recursos

* **Múltiplos planejamentos em abas:** crie desafios independentes para diferentes objetivos (reserva de emergência, viagem, compras, etc.) com atalhos rápidos para 100, 200 e 500.
* **Grade interativa de depósitos:** toque nos números para marcá-los como guardados no seu próprio ritmo.
* **Resumo em tempo real:** acompanhe o total acumulado, o valor restante, a contagem de itens marcados e a barra de progresso.
* **Gráfico de evolução:** compare visualmente o seu acumulado real (linha verde) com a curva prevista (linha tracejada) usando `flet-charts`.
* **Dicas de planejamento (6 meses):** sugestões automáticas de divisão dos depósitos por **dia** (incluindo a estratégia dos pares de Gauss), **semana**, **quinzena** e **mês**.
* **Privacidade e uso offline:** todos os dados são salvos localmente no dispositivo (`progresso_poupanca.json`), sem anúncios, sem rastreadores e sem necessidade de internet.

---

## Tecnologias Utilizadas

* **Python 3**
* **Flet** (interface multiplataforma em Flutter)
* **flet-charts** (gráficos nativos de evolução)

---

## Como Executar Localmente

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/SEU_USUARIO/poupanca_progressiva.git
   cd poupanca_progressiva
   ```

2. **Crie um ambiente virtual e instale as dependências:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install flet flet-charts
   ```

3. **Execute o aplicativo no PC:**
   ```bash
   flet run poupanca_progressiva.py
   ```

4. **Testar no Android (via rede local com o app Flet):**
   ```bash
   flet run --android poupanca_progressiva.py
   ```

---

## Como Gerar o APK (Android)

Para compilar o aplicativo localmente:

```bash
rm -rf build
flet build apk
```

O arquivo `.apk` gerado ficará disponível em `build/apk/`.

---

## Estrutura para F-Droid / Fastlane

Os metadados de publicação (título, descrições, changelog, ícone e capturas de tela) seguem o padrão Fastlane em:

```text
fastlane/metadata/android/pt-BR/
├── title.txt
├── short_description.txt
├── full_description.txt
├── changelogs/
│   └── 1.txt
└── images/
    ├── icon.png
    └── phoneScreenshots/
```

---

## Licença

Este projeto é distribuído sob a licença **MIT** — veja o arquivo [LICENSE](LICENSE) para mais detalhes.
