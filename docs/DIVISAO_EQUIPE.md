# Divisão da equipe (5 integrantes)

Cada pessoa é dona de módulos, de testes e de uma parte do artigo e da apresentação.
Os commits abaixo são o plano; só devem ser feitos quando a mudança existir e funcionar.
Nada de commit em nome de outra pessoa, e a revisão por Pull Request é cruzada.

| # | Responsável por | Módulos | Revisa o PR de |
|---|---|---|---|
| Ruan Kleydson | Modelo matemático e cálculo | `geometry.py`, `lighting.py`, `tests/test_lighting.py` | 3 |
| Niaggy Novoa | Interface e interação | `interface.py`, `main.py` | 4 |
| Alan Martins | Mapa de calor e renderização | `heatmap.py`, `drawing.py`, `tests/test_heatmap.py` (parte do mapa) | 1 |
| Karlos Danyel | Cena, obstáculos e persistência | `light_source.py`, `scene.py`, obstáculos, cenários F1–F3, exportação | 5 |
| Jonas dos Santos| Testes, desempenho, documentação e artigo | `benchmark.py`, `make_figures.py`, README, artigo, slides | 2 |

## Commits previstos por pessoa

**Ruan – Modelo e cálculo**
- feat: funções de geometria (malha, distância, limites)
- feat: atenuação P/(1+k·d²) de uma lâmpada
- feat: soma de várias fontes com limite de faixa
- test: zero, uma e duas fontes, bordas e referência com laços
- fix: tratamento de casos de borda encontrados nos testes

**Niaggy – Interface**
- feat: janela, loop principal e área da sala
- feat: botões de adicionar e remover lâmpada
- feat: selecionar e arrastar com o mouse
- feat: intensidade por botões e roda do mouse
- feat: pausar, limpar, reiniciar e trocar malha
- fix: cliques e seleção nas bordas da sala

**Alan – Mapa de calor**
- feat: normalização e paleta azul→vermelho
- feat: conversão da matriz em Surface e escala para a sala
- feat: legenda do mapa
- feat: desenho de lâmpadas, seleção e obstáculos
- test: cores nos extremos e valores fora da faixa

**Karlos – Cena e extras**
- feat: dataclass da lâmpada e classe Scene (adicionar, mover, remover)
- feat: obstáculos retangulares e teste segmento–retângulo
- feat: salvar e carregar cenários em JSON
- feat: exportação PNG e CSV
- test: ida e volta do JSON, limites de intensidade

**Jonas – Testes, medições e documentação**
- chore: estrutura do repositório, .gitignore, requirements
- test: organização da suíte com unittest
- feat: script de benchmark com semente fixa
- docs: results.csv e ambiente.txt com medições reais
- docs: README com instalação, controles e limitações
- docs: artigo IEEE (estrutura, depois resultados) e slides

## Apresentação (10 min de fala + demo, 5 pessoas)

Segue a estrutura de slides do guia; as falas estão nas notas de cada slide.

| # | Slides | Tempo | Fala |
|---|---|---|---|
| 1 | 1 e 2 | ~1 min 40 s | Introdução, apresentação da equipe, problema, objetivos e escopo do projeto |
| 2 | 3 | ~1 min 30 s | Modelo matemático, fórmula de atenuação, soma das contribuições das lâmpadas, normalização e mapa de calor |
| 3 | 4 | ~1 min 30 s | Arquitetura do sistema, organização dos módulos, separação entre cálculos e interface e testes unitários |
| 4 | 5 | ~2 min | Demonstração de interação: adicionar e movimentar lâmpadas, alterar intensidade, adicionar obstáculos, modificar resolução, salvar cenários e exportar |
| 5 | 6 e 7 | ~2 min 30 s | Resultados de desempenho, comparação NumPy/Python, limitações, conclusão e próximos passos |

**Slide 8 — Perguntas e arguição:** participação de todos os integrantes.