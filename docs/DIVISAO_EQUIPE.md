# Divisão da equipe (5 integrantes)

Cada pessoa é dona de módulos, de testes e de uma parte do artigo e da apresentação.
Os commits abaixo são o plano; só devem ser feitos quando a mudança existir e funcionar.
Nada de commit em nome de outra pessoa, e a revisão por Pull Request é cruzada.

| # | Responsável por | Módulos | Revisa o PR de |
|---|---|---|---|
| 1 | Modelo matemático e cálculo | `geometry.py`, `lighting.py`, `tests/test_lighting.py` | 3 |
| 2 | Interface e interação | `interface.py`, `main.py` | 4 |
| 3 | Mapa de calor e renderização | `heatmap.py`, `drawing.py`, `tests/test_heatmap.py` (parte do mapa) | 1 |
| 4 | Cena, obstáculos e persistência | `light_source.py`, `scene.py`, obstáculos, cenários F1–F3, exportação | 5 |
| 5 | Testes, desempenho, documentação e artigo | `benchmark.py`, `make_figures.py`, README, artigo, slides | 2 |

## Commits previstos por pessoa

**1 – Modelo e cálculo**
- feat: funções de geometria (malha, distância, limites)
- feat: atenuação P/(1+k·d²) de uma lâmpada
- feat: soma de várias fontes com limite de faixa
- test: zero, uma e duas fontes, bordas e referência com laços
- fix: tratamento de casos de borda encontrados nos testes

**2 – Interface**
- feat: janela, loop principal e área da sala
- feat: botões de adicionar e remover lâmpada
- feat: selecionar e arrastar com o mouse
- feat: intensidade por botões e roda do mouse
- feat: pausar, limpar, reiniciar e trocar malha
- fix: cliques e seleção nas bordas da sala

**3 – Mapa de calor**
- feat: normalização e paleta azul→vermelho
- feat: conversão da matriz em Surface e escala para a sala
- feat: legenda do mapa
- feat: desenho de lâmpadas, seleção e obstáculos
- test: cores nos extremos e valores fora da faixa

**4 – Cena e extras**
- feat: dataclass da lâmpada e classe Scene (adicionar, mover, remover)
- feat: obstáculos retangulares e teste segmento–retângulo
- feat: salvar e carregar cenários em JSON
- feat: exportação PNG e CSV
- test: ida e volta do JSON, limites de intensidade

**5 – Testes, medições e documentação**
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
| 5 | 1 | ~1 min | Capa, equipe e roteiro |
| 1 | 2 e 3 (primeira metade) | ~2 min | Problema, escopo, fórmula de atenuação e soma |
| 3 | 3 (segunda metade) e 4 | ~2 min | Normalização e cor; arquitetura em módulos |
| 2 | 5 (passos 1–3) e 7 | ~2,5 min | Demo de interação (adicionar, arrastar, intensidade); conclusão |
| 4 | 5 (passos 4–6) | ~1,5 min | Demo de obstáculos, malha, cenários e exportação |
| 5 | 6 | ~1 min | Medições e limitações |

Todos precisam saber responder sobre o projeto inteiro na arguição de 3 minutos
(o último slide lista as perguntas mais prováveis nas notas).
