# GUARDADOS · Held Breath · o jogo (beta 1)

*20 dez 2026 · feito numa noite, enquanto o Diogo jantava. Nenhuma criança testou.*

**Para jogar:** dois cliques em `dist/GUARDADOS_HELD_BREATH.html` (arquivo único, 3,3 MB, abre sem internet, no PC e no celular). O mesmo jogo está no artifact privado do Claude.

## O que é
Mistério + procurar coisas escondidas + escape room, em 4 salas e uns 15 minutos. A história, as salas e as regras estão na `BIBLIA.md`.

| Sala | O que a criança faz | A "fechadura" |
|---|---|---|
| 1 · Antiquário | Acha a lupa, a chave, o caderno do Zeca e a apostila do Bento | Abre a gaveta com a chave, esfrega as 3 marcas do objeto (cada uma mostra uma lembrança) e segura o dedo até ele esquentar |
| 2 · O barco, 1920 | Acha o Khamis por pistas, depois o kit do mergulhador | Aprende o código: 4 puxões na corda = "me puxa" |
| 3 · Fundo do mar | Acha 5 ostras camufladas antes do fôlego **dele** acabar | Puxa a corda 4 vezes para subir |
| 4 · O nó | "Para. Olha primeiro.": segue a corda com o dedo até o nó | Faz voltinhas para soltar e todo mundo puxa |
| Fim | Desenha o objeto; o desenho aparece na mão do cliente | A moeda de Dom Pedro brilha: próximo episódio |

Extras escondidos: 3 pérolas e o Dom 2 vezes. Sem game over. Depois de 22 s parado, alguém aponta a região; depois de 45 s, o objeto pisca. Nunca acha pela criança.

## Testado
Robô (`src/robo.js`) joga do começo ao fim, com mouse de verdade no esfregar, no nó e no desenho, em 5 telas: celular em pé (390×844) e deitado, tablet, 1366×600 e 1920×837. **0 erros em todas.**

## Imagens
18 gerações no Higgsfield (Nano Banana), a partir dos elements BP- e HB- de vocês. Os objetos escondidos foram recortados e colados em posição conhecida, então o jogo sabe exatamente onde está cada um. Job ids das gerações em `src/GERACOES.md`.

## O que ainda falta (honesto)
1. **Vozes do elenco.** Hoje fala a voz do aparelho. Achei no Drive as referências (`ref_zeca_7s.wav`, `CORA VOZ.MP3`, `voz bento.MP3`); falta gerar as falas com elas.
2. **Clipes do filme.** O corte v76 no Drive passa do limite de 10 MB do conector, então não entrou nenhum vídeo. Com os blocos soltos dá para pôr o vídeo na travessia (loja → barco) e no "todo mundo puxa".
3. **Cara do mergulhador muda** entre as imagens (cabelo curto num quadro, comprido no amanhecer). O Khamis está consistente (pano vermelho).
4. O objeto do filme é de madeira; a folha HB-CLIPE-FORMA fala em chifre. Usei madeira, como no filme.
5. Revisor nativo para os termos árabes e para o código de puxões (simplificado para criança).

## Refazer
```
python3 src/recorta.py      # recorta objetos das folhas de fundo branco (gen/)
python3 src/monta_cenas.py  # esconde objetos nas cenas e grava build/alvos.json
python3 src/prepara.py      # historia, retratos, icones, sprites
python3 src/monta.py        # gera dist/
node src/robo.js 390 844 cel
```
