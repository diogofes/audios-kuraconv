# GUARDADOS · Held Breath · o jogo

**Versão atual: v2** (`dist2/GUARDADOS_HELD_BREATH_v2.html`, arquivo único de 10 MB que abre sem internet no PC e no celular). A v1 continua em `dist/` só para comparação.

## O que mudou da v1 para a v2
| Pedido do Diogo | O que foi feito |
|---|---|
| UI e UX fracos | Interface de jogo, sem cara de site: cena em tela cheia, letreiro de capítulo, diálogo de cinema com tarjas e texto que se escreve sozinho, caderno de pistas escritas à mão, ícones desenhados, fontes Caveat (à mão) e Baloo |
| Mistério | Começa no escuro com um sussurro ("guarda pra mim… até o verão") que só se explica no fim. A loja é explorada de noite, com lanterna. As pistas são charadas ("o Vô esconde a chave perto do tempo") |
| Imersão: "você não entra na loja" | A câmera sai da rua, entra pela porta da loja e desce com as crianças. Cada cena é 3D por profundidade (mapa de profundidade + WebGL): mexe o mouse ou incline o celular e a cena se desloca em camadas. Arrasta para olhar em volta, pinça para aproximar. Água com luz ondulando no fundo do mar |
| Educativo (com o conselho) | A criança investiga como um historiador: **observa, faz hipótese, testa com prova, conclui**. A ficha de museu do objeto só é preenchida arrastando provas. Hipóteses erradas são riscadas na frente dela |
| Trilha | 5 músicas (loja, barco, fundo, nó, fim) e 12 efeitos (ondas, relógios, gaveta, corda, respiração, carimbo, lápis, coração…) |

## O caminho (uns 20 minutos)
1. **Abertura:** escuro, um sussurro, título.
2. **A caixinha:** o cliente traz o objeto. O Vô apresenta a ficha de museu: duas hipóteses entram ("veio de Dubai", "era do Khamis?").
3. **Naquela noite:** fachada da loja, a câmera entra pela porta. As crianças descem a escada no escuro.
4. **A loja no escuro:** lanterna e charadas. No escuro não se acha nada: é preciso iluminar.
5. **A gaveta:** arrastar a chave até a gaveta.
6. **Investigar o objeto:** três sentidos como ferramentas (tocar, cheirar, lupa). Cada um gera um cartão de observação que a criança arrasta para o campo certo da ficha (material, cheiro, marcas). A lupa revela três lembranças. Hipótese: "prendedor de roupa?". Segurar o dedo: o objeto esquenta.
7. **O barco:** interrogar a tripulação (8 pessoas, cada uma dá uma pista) até achar o Khamis. Não vale chutar: é preciso ouvir antes.
8. **O kit:** charadas no barco cheio.
9. **A prova:** arrastar o prendedor até o lugar certo no rosto do mergulhador. "Prendedor de roupa" é riscado. O sinal da corda: puxão forte (gesto de puxar para baixo).
10. **Um minuto lá embaixo:** o relógio conta os segundos sem respirar. Ostras camufladas. Puxão forte para subir. A ficha anota quantos segundos ele ficou.
11. **O nó:** "Para. Olha primeiro." Seguir a corda com o dedo, voltinhas para soltar, todos puxam.
12. **A promessa:** "Guarda pra mim até o verão" (o sussurro do começo). "Era do Khamis?" é riscado.
13. **Ontem e hoje:** régua entre Dubai em 1920 e hoje, do mesmo lugar. A criança separa o que mudou e o que continua.
14. **De volta à loja:** desenho para a ficha, entrega ao cliente, a pergunta que fica em aberto.
15. **Caso resolvido:** carimbo na ficha, missão em casa (ficha em branco para um objeto da família), nota para pais e professores, o que é verdade no jogo, a moeda de Dom Pedro brilhando.

## O que a criança aprende (BNCC)
- **EF02HI04 e EF02HI05:** objetos como fontes de memória e história; função, uso e significado de um objeto.
- **EF03HI12:** o trabalho em outro tempo e lugar (mergulhador e saib).
- **EF04HI01:** mudanças e permanências (ontem e hoje).
- O método: observar, levantar hipótese, testar, concluir. A missão em casa leva o método para fora do jogo.

## Fatos (com fonte) e o que é inventado
- Mergulhador (ghais) e parceiro da corda (saib); o mergulhador puxava a corda para ser trazido de volta. Prendedor de nariz de madeira, osso ou casco de tartaruga; mergulhos de cerca de um minuto; temporada no verão. Fontes: Qatar Digital Library, The National, Khaleej Times, AramcoWorld.
- Petróleo em Dubai: 1966. Emirados Árabes Unidos: 1971.
- Khamis, o mergulhador e o cliente são inventados. O código da corda foi simplificado para "puxão forte".

## Testado
`src/robo2.js` joga do começo ao fim com mouse de verdade na lanterna, na gaveta, no cartão da ficha, na lupa, no prendedor, no puxão, no nó, na régua e no desenho. Telas: 1920×837, 1366×600, tablet 820×1180, celular 390×844 em pé e deitado.

## Ainda falta
1. **Cenas do filme no lugar das falas (em inglês, com legenda).** Esperando o vídeo do Held Breath: o do Drive tem 20 MB e o conector só baixa até 10 MB.
2. Vozes: enquanto o filme não entra, fala a voz do aparelho.
3. Rosto do mergulhador varia entre imagens.
4. Revisor nativo para termos árabes.

## Refazer
```
python3 src/recorta.py && python3 src/monta_cenas.py && python3 src/prepara.py && python3 src/prepara2.py
python3 src/monta2.py
node src/robo2.js 390 844 cel
```
