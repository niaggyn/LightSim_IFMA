# LightSim

Simulador 2D interativo de distribuição de iluminação em ambientes internos, desenvolvido para a avaliação P3 da disciplina de **Fundamentos de Computação Gráfica** (IFMA, Campus Santa Inês).

## Visão Geral

### Problema e Objetivo
Projetar e compreender como fontes de luz e obstáculos influenciam a distribuição luminosa em um espaço físico costuma exigir ferramentas complexas ou cálculos manuais pouco visuais. O **LightSim** resolve esse problema oferecendo uma bancada didática 2D em tempo real: o usuário configura uma sala retangular (padrão `8,0 × 5,0 m`), posiciona e move lâmpadas, ajusta intensidades, insere obstáculos retangulares e observa instantaneamente o mapa de calor resultante.

> **Nota de escopo:** O modelo adotado é didático e gera valores **relativos** (faixa `0–150`). Ele não substitui medições fotométricas reais em lux nem simula reflexão, absorção de materiais ou temperatura de cor.

### Modelo Matemático
Para uma lâmpada posicionada em $(x_l, y_l)$ com intensidade $P$, a contribuição no ponto $(x, y)$ da malha é dada por:

```text
I(x, y) = P / (1 + k · d²),    d² = (x − xl)² + (y − yl)²
```

- **Fator de atenuação:** `k = 1,0 m⁻²` (padrão).
- **Sobreposição e teto:** as contribuições de todas as lâmpadas são somadas e o resultado final é limitado ao intervalo `[0, 150]` para mapeamento de cor.
- **Atenuação por obstáculos:** obstáculos retangulares permitem a passagem de `15%` da luz (`BLOCK_FACTOR = 0.15`) quando o segmento lâmpada → ponto os atravessa (teste de interseção segmento–retângulo vetorizado pelo método de Liang-Barsky).

### Limitações Conhecidas
- Simulação restrita a uma planta baixa 2D simplificada.
- Sem cálculo de reflexão difusa/especular, absorção por material ou temperatura de cor (obstáculos apenas atenuam).
- Escala de intensidade relativa, dependente de `k` e do teto `150`.
- O tempo de desenho do Pygame é medido apenas no painel em tempo real da aplicação, não compondo os CSVs de benchmark headless.

---

## Arquitetura Inicial

A aplicação foi estruturada com **separação entre o núcleo de cálculo/estado e a camada gráfica (Pygame)**. Os módulos `geometry`, `lighting`, `heatmap` e `scene` não importam Pygame, permitindo execução headless para testes unitários e benchmarks de desempenho.

### Visão em Camadas e Fluxo de Dados

```text
+-------------------------------------------------------------------+
| Camada de Interface e Renderização (Pygame)                       |
|  main.py  -->  src/interface.py (eventos, botões, HUD, atalhos)   |
|                    |                          ^                   |
|                    v                          | Surface + HUD     |
|               src/drawing.py (renderiza mapa, lâmpadas, legenda)  |
+--------------------+--------------------------+-------------------+
                     | comandos / leitura       | matriz RGB uint8
                     v                          |
+-----------------------------------------------+-------------------+
| Camada de Domínio e Persistência                                  |
|  src/scene.py (Scene: sala, lâmpadas, obstáculos, JSON, PNG/CSV)  |
|  src/light_source.py (LightSource: dataclass e serialização)      |
+--------------------+--------------------------+-------------------+
                     | vetores (xs, ys)         | matriz escalar
                     v                          |
+-----------------------------------------------+-------------------+
| Núcleo Matemático e Mapa de Calor (NumPy / Stdlib, sem Pygame)    |
|  src/geometry.py  -> malha, distâncias, interseção Liang-Barsky   |
|  src/lighting.py  -> atenuação e soma vetorizada (total_map)      |
|  src/heatmap.py   -> normalização [0, 1] e paleta azul->vermelho  |
+-------------------------------------------------------------------+
```

### Stack Tecnológica

| Componente | Tecnologia / Versão | Finalidade |
|---|---|---|
| Linguagem | Python `>= 3.10` | Base da aplicação e scripts |
| Interface e Renderização | `pygame >= 2.5` | Janela, loop de eventos, controles e desenho 2D |
| Computação Numérica | `numpy >= 1.24` | Cálculo vetorizado da malha e mapa de calor |
| Testes Unitários | `unittest` (stdlib) | Verificação matemática e de renderização headless |
| Figuras do Artigo | `matplotlib` (opcional) | Geração de gráficos em `scripts/make_figures.py` |
| Variáveis de Ambiente | `[A definir]` | Sem variáveis `.env` obrigatórias nesta etapa |

### Estrutura Inicial de Diretórios

```text
lightsim/
├── main.py                     # Ponto de entrada da aplicação (App().run())
├── requirements.txt            # Dependências principais (pygame, numpy)
├── README.md                   # Documentação principal do projeto
├── docs/
│   ├── DIVISAO_EQUIPE.md       # Planejamento detalhado de módulos, PRs e apresentação
│   ├── ambiente.txt            # Registro do ambiente de execução dos benchmarks
│   ├── results.csv             # Medições de tempo de cálculo e conversão em cor
│   ├── article/                # Artigo IEEE (.docx / .pdf)
│   ├── images/                 # Figuras geradas para o artigo e slides
│   └── slides/                 # Apresentação do projeto (.pptx / .pdf)
├── exports/                    # Saída de exportações PNG e CSV da cena (tecla E)
├── scripts/
│   ├── benchmark.py            # Benchmark reproduzível (semente fixa) -> docs/results.csv
│   └── make_figures.py         # Geração das figuras em docs/images/
├── src/
│   ├── __init__.py
│   ├── geometry.py             # Malha (make_axes), distâncias e interseção segmento–retângulo
│   ├── light_source.py         # Dataclass LightSource e limites de intensidade
│   ├── lighting.py             # Cálculo vetorizado (NumPy) e referência com laços
│   ├── heatmap.py              # Normalização e interpolação da paleta azul → vermelho
│   ├── scene.py                # Estado da sala, lâmpadas, obstáculos e JSON/CSV
│   ├── drawing.py              # Desenho da sala, mapa de calor, legenda e botões (Pygame)
│   └── interface.py            # Loop principal, eventos de mouse/teclado e painel de métricas
└── tests/
    ├── __init__.py
    ├── test_heatmap.py         # Testes de normalização e cores nos extremos
    └── test_lighting.py        # Testes do modelo matemático e referência com laços
```

---

## Equipe e Divisão de Responsabilidades

Baseado em [`docs/DIVISAO_EQUIPE.md`](docs/DIVISAO_EQUIPE.md). Cada integrante é responsável por seus módulos, testes correspondentes, parte do artigo/apresentação e revisão cruzada de Pull Requests.

| Integrante (GitHub) | Papel / Módulo Responsável | Escopo de Atuação | Revisa PR de |
|---|---|---|---|
| Integrante 1 (`[A definir]`) | Modelo Matemático e Cálculo (`src/geometry.py`, `src/lighting.py`, `tests/test_lighting.py`) | Geração da malha, distâncias, limites, atenuação `P/(1+k·d²)`, soma de múltiplas fontes, função de referência com laços e casos de borda | Integrante 3 |
| Integrante 2 (`[A definir]`) | Interface e Interação (`src/interface.py`, `main.py`) | Janela Pygame, loop principal, botões, seleção/arraste de lâmpadas, ajuste de intensidade (botões/scroll), atalhos de pausa/limpeza/reinício/malha e correções de clique | Integrante 4 |
| Integrante 3 (`[A definir]`) | Mapa de Calor e Renderização (`src/heatmap.py`, `src/drawing.py`, `tests/test_heatmap.py`) | Normalização, paleta azul → vermelho, conversão para `Surface`, legenda de escala, desenho de lâmpadas/seleção/obstáculos e testes de extremos de cor | Integrante 1 |
| Integrante 4 (`[A definir]`) | Cena, Obstáculos e Persistência (`src/light_source.py`, `src/scene.py`) | Dataclass `LightSource`, classe `Scene`, obstáculos retangulares e teste segmento–retângulo, cenários `F1–F3` em JSON, exportação PNG/CSV e testes de serialização | Integrante 5 |
| Integrante 5 (`[A definir]`) | Testes, Desempenho e Documentação (`scripts/benchmark.py`, `scripts/make_figures.py`, `README.md`, `docs/`) | Estrutura do repositório, `.gitignore`, `requirements.txt`, organização da suíte `unittest`, benchmarks com semente fixa, artigo IEEE e slides | Integrante 2 |

---

## Roadmap / Etapas de Desenvolvimento

Acompanhamento incremental baseado nas entregas planejadas da equipe:

- [ ] **Etapa 1 — Infraestrutura e Setup do Repositório:** Estrutura de pastas, `.gitignore`, `requirements.txt` e organização da suíte `unittest`.
- [ ] **Etapa 2 — Núcleo Matemático e Geometria:** Funções de malha e limites (`geometry.py`), atenuação e soma vetorizada de fontes (`lighting.py`) e testes comparativos com referência em laços (`test_lighting.py`).
- [ ] **Etapa 3 — Cena, Obstáculos e Persistência:** Dataclass `LightSource`, classe `Scene`, obstáculos retangulares com interseção segmento–retângulo, cenários JSON (`F1–F3`) e exportação PNG/CSV.
- [ ] **Etapa 4 — Mapa de Calor e Renderização:** Normalização e paleta azul → vermelho (`heatmap.py`), conversão em `Surface`, legenda e renderização de elementos na sala (`drawing.py`) com testes (`test_heatmap.py`).
- [ ] **Etapa 5 — Interface e Interação:** Loop principal (`main.py`, `interface.py`), controles de mouse/teclado, botões laterais, ajuste de resolução da malha e painel de métricas/FPS.
- [ ] **Etapa 6 — Benchmarks, Documentação e Artigo:** Script `benchmark.py` com semente fixa (`docs/results.csv`, `docs/ambiente.txt`), figuras (`make_figures.py`), documentação consolidada, artigo IEEE e slides de apresentação.

---

## Configuração e Execução (Setup Inicial)

### Pré-requisitos
- **Python 3.10** ou superior.
- `pip` e suporte a ambiente virtual (`venv`).

### Instalação e Execução

```bash
# 1. Clonar o repositório
git clone <URL-DO-REPOSITORIO>
cd lightsim

# 2. Criar e ativar o ambiente virtual
python -m venv .venv
# Windows (PowerShell/CMD):
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Executar a aplicação
python main.py
```

### Controles da Aplicação

| Ação | Como fazer |
|---|---|
| Adicionar lâmpada | Botão ou tecla `A`, depois clique na sala |
| Mover lâmpada | Clicar e arrastar |
| Remover lâmpada | Selecionar + `Del`, ou botão direito sobre ela |
| Mudar intensidade | Botões `−` / `+` ou roda do mouse (lâmpada selecionada) |
| Desenhar obstáculo | Botão ou tecla `O`, depois arrastar na sala |
| Remover obstáculo | Botão direito sobre ele |
| Trocar resolução da malha | Tecla `G` (baixa `80×50`, média `160×100`, alta `320×200`) |
| Pausar / retomar | `Espaço` |
| Limpar / reiniciar | `C` / `R` |
| Salvar cenário | `F1`, `F2`, `F3` |
| Carregar cenário | `1`, `2`, `3` |
| Exportar PNG + CSV | `E` (arquivos salvos em `exports/`) |

O painel inferior exibe em tempo real: número de lâmpadas, pontos da malha, tempo de cálculo, tempo de conversão em cor, tempo de desenho e FPS.

### Testes e Medições

```bash
# Executar a suíte de testes unitários (sem abrir janela gráfica)
python -m unittest discover -s tests -t .

# Executar benchmark e atualizar docs/results.csv e docs/ambiente.txt
python scripts/benchmark.py

# Regerar figuras do artigo e slides em docs/images/ (requer matplotlib)
python scripts/make_figures.py
```

> **Observação:** Os tempos registrados em `docs/results.csv` dependem do hardware utilizado (especificado em `docs/ambiente.txt`). Execute `scripts/benchmark.py` na máquina de apresentação caso queira atualizar os dados locais.
