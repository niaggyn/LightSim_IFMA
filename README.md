# LightSim

Simulador 2D de distribuição de iluminação em ambientes, feito para a avaliação P3 de
Fundamentos de Computação Gráfica (IFMA, Campus Santa Inês).

Você monta uma sala retangular, coloca lâmpadas, arrasta, muda a intensidade e vê na hora
um mapa de calor da iluminação estimada. O modelo é didático: os valores são **relativos** e
não substituem medição em lux.

## Como rodar

Python 3.10 ou superior.

```bash
git clone https://github.com/niaggyn/LightSim_IFMA
cd LightSim_IFMA
python -m venv .venv
# Windows: .venv\Scripts\activate      Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Controles

| Ação | Como fazer |
|---|---|
| Adicionar lâmpada | botão ou tecla `A`, depois clique na sala |
| Mover lâmpada | clicar e arrastar |
| Remover lâmpada | selecionar + `Del`, ou botão direito sobre ela |
| Mudar intensidade | botões `−` / `+` ou roda do mouse (lâmpada selecionada) |
| Desenhar obstáculo | botão ou tecla `O`, depois arrastar na sala |
| Remover obstáculo | botão direito sobre ele |
| Trocar resolução da malha | tecla `G` (baixa 80×50, média 160×100, alta 320×200) |
| Pausar / retomar | `Espaço` |
| Limpar / reiniciar | `C` / `R` |
| Salvar cenário | `F1`, `F2`, `F3` |
| Carregar cenário | `1`, `2`, `3` |
| Exportar PNG + CSV | `E` (arquivos em `exports/`) |

O painel embaixo da sala mostra número de lâmpadas, pontos da malha, tempo de cálculo,
tempo de conversão em cor, tempo de desenho e FPS.

## Modelo

Para uma lâmpada em (xl, yl) com intensidade P, a contribuição no ponto (x, y) é

```
I(x, y) = P / (1 + k · d²),    d² = (x − xl)² + (y − yl)²
```

com k = 1,0 m⁻². As contribuições são somadas e o total é limitado a 0–150 (escala da cor).
Obstáculos retangulares deixam passar 15 % da luz de uma lâmpada quando o segmento
lâmpada→ponto os atravessa.

## Estrutura

```
main.py                 ponto de entrada
src/geometry.py         malha, distância, interseção segmento–retângulo
src/light_source.py     dados da lâmpada
src/lighting.py         cálculo (NumPy) e versão com laços para comparação
src/heatmap.py          normalização e paleta de cores
src/scene.py            sala, lâmpadas, obstáculos, JSON/CSV
src/drawing.py          desenho com Pygame
src/interface.py        eventos, botões e painel
tests/                  testes unitários (unittest)
scripts/benchmark.py    mede tempos e grava docs/results.csv
scripts/make_figures.py gera as figuras do artigo
docs/                   resultados, figuras, artigo e slides
```

`geometry`, `lighting`, `heatmap` e `scene` não importam Pygame, então rodam e são testados
sem abrir janela.

## Testes e medições

```bash
python -m unittest discover -s tests -t .
python scripts/benchmark.py        # reescreve docs/results.csv e docs/ambiente.txt
python scripts/make_figures.py     # refaz as figuras
```

Os tempos do `results.csv` dependem da máquina. O arquivo `docs/ambiente.txt` registra onde
cada medição foi feita; rode o benchmark no computador da apresentação se quiser números
dele.

## Limitações

- Ambiente 2D, uma planta simplificada.
- Sem reflexão, absorção, material ou temperatura de cor; obstáculos só atenuam.
- Valores relativos; a escala de cor depende de `k` e do teto de 150.
- O tempo de desenho do Pygame só aparece no painel da aplicação, não no benchmark.

## Equipe

Veja `docs/DIVISAO_EQUIPE.md`.
