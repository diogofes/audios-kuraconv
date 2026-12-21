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
`src/robo2.js` joga do começo ao fim com mouse de verdade na lanterna, na gaveta, no cartão da ficha, na lupa, no prendedor, no puxão, no nó, na régua e no desenho. Telas: 1920×837, 1366×600, tablet 820×1180, celular 390×844 em pé e deitado. Também confere que a cena do filme toca, que a legenda PT e a fala EN aparecem e que a cena acaba sozinha.

## Cenas do filme (v2.1)
As falas agora são as cenas do próprio filme, em inglês, com legenda em português e a fala original embaixo. 40 dos 48 clipes do Held Breath (baixados do Higgsfield, `gen/clipes/lista.txt`) entram no jogo; a transcrição de cada um veio da análise de vídeo do Higgsfield e foi conferida com os prompts. Enquanto a cena toca, a música abaixa; tocar na tela pula a cena; quando a cena acaba, o diálogo segue sozinho. Onde o filme não tem a fala (instruções do jogo, a ficha), continua o texto com a voz do aparelho.
Ficaram de fora as cenas que contradizem o jogo: no filme a Cora fica na loja, no jogo ela viaja junto (K01, K15), e algumas repetidas (V64-03, V69-62, V70-129, V70-143, V74-66, K11).
Clipes comprimidos em `build/vid/` (854×480, H.264, 11 MB). Arquivo único: 22 MB.

## Ainda falta
1. Rosto do mergulhador varia entre imagens.
2. Revisor nativo para termos árabes.
3. Tempos das legendas com duas falas no mesmo clipe (tâmaras, "já comeu tâmara?") foram medidos no olho: conferir.

## Refazer
```
python3 src/recorta.py && python3 src/monta_cenas.py && python3 src/prepara.py && python3 src/prepara2.py
python3 src/monta2.py
node src/robo2.js 390 844 cel
```

## Protótipo 3D da corda (v3)

Cena 3D de verdade (three.js) em um único HTML offline: `dist3/proto3d.html` (cerca de 2,5 MB).

- **Modelos**: feitos 100% local no Blender 4.0, por script, sem nenhum serviço pago:
  `blender -b --factory-startup -P src/blender/monta_3d.py -- build/glb`.
  Saem 3 arquivos: barco.glb (dhow), personagens.glb (Khamis, Mergulhador, Bento, Zeca e Dom, com juntas nomeadas) e fundo.glb (pedras, ostras, algas e corais).
  As cores ficam nos vértices: 1 material só, poucas chamadas de desenho.
- **Motor**: `src/three_entry.js` gera `build/three.iife.js` com o esbuild (three 0.187, só as classes usadas).
- **Montagem**: `python3 src/monta_proto3d.py`.
- **Teste**: `node src/proto3d_robo.js 390 844 cel` joga os 3 mergulhos e mede o desempenho com a CPU a 1x, 4x e 6x.
- **O que tem na cena**:
  - mar com ondas (o barco balança com as mesmas ondas) e superfície vista por cima e por baixo;
  - neblina por profundidade, cáusticas no fundo, raios de luz, bolhas e partículas;
  - corda 3D com física verlet, e um brilho que sobe pela corda quando o mergulhador dá o sinal;
  - câmera que segue o mergulho;
  - animação procedural das juntas;
  - o mergulhador recolhe ostras.
- `src/proto_corda.html` é o protótipo 2,5D anterior, guardado só para comparar.

## Personagens 3D a partir das fichas

Os bonecos feitos por código (`monta_3d.py`) foram reprovados porque ficavam longe do nível das fichas.
Agora cada modelo é gerado a partir da própria ficha, de graça, **aqui mesmo, só com CPU** (não precisa do computador do Diogo nem de placa de vídeo).

1. **Entrada:** recortes sem fundo em `build/fichas3d/*_recorte.png`.
   - Khamis, mergulhador, Bento e Zeca: imagem de corpo inteiro em pose A.
   - Dom: imagem de perfil.
   - As imagens já tinham sido geradas e pagas no Higgsfield (jobs 66c1cdee, e98466a2, 548ddac9, c8e10c97, 026608e3). As originais ficam fora do git.
2. **Textura:** `python3 src/ia3d/prepara_textura.py recorte.png build/ia3d/nome_atlas.jpg humano|lado [limpa]`.
   - A metade esquerda é a frente, tirada da própria imagem.
   - A metade direita são as costas: o corpo espelhado, e a parte de trás da cabeça pintada com a cor do cabelo, boné ou pano.
   - `limpa` apaga das costas os detalhes pequenos do peito, como o colar com o fitaam e o botão. Usado no mergulhador e no Khamis.
   - Para evitar sujeira na textura:
     - a borda do recorte é encolhida 3 px, para não sobrar halo branco;
     - manchas brancas presas dentro da silhueta (entre as pernas do Dom, por exemplo) são retiradas.
   - Também grava, linha a linha, os trechos da silhueta da imagem.
3. **Forma 3D:** `python src/ia3d/gera_forma.py recorte.png forma.glb 20 384 mini-turbo`.
   - Usa o Hunyuan3D-2mini da Tencent na CPU, com a decodificação FlashVDM. Leva de 7 a 8 minutos por personagem; sem FlashVDM eram 30.
   - Ambiente: `/opt/h3d/venv` com Python 3.11, torch CPU, transformers 4.46.3, diffusers 0.31.0 e huggingface_hub 0.36.2. Versões mais novas quebram o carregamento.
   - A malha bruta também é salva, antes de qualquer limpeza.
4. **Tratamento:** `blender -b --factory-startup -P src/blender/pos_personagem.py -- forma.glb saida.glb Nome altura 10000 giro atlas.jpg`.
   - Limpa a malha:
     - tira os pedaços soltos menores que 12% do corpo (cascas e farelos que a IA deixa em volta);
     - acerta a escala, põe os pés no chão e reduz para 10 mil triângulos (9 mil no Dom).
   - Projeta a textura:
     - casa a silhueta da malha com a silhueta da imagem, parte por parte e linha a linha (braço com braço, tronco com tronco), em vez de projetar reto;
     - corrige as faces que ficariam esticadas entre duas partes.
   - Monta o esqueleto:
     - humanos têm 15 ossos; ombro, cotovelo e mão saem da silhueta (a axila é onde o braço se separa do tronco) e o pescoço é a linha mais estreita acima dos ombros;
     - o Dom tem corpo, cabeça, rabo e 4 patas.
   - Calcula os pesos:
     - por calor, com tudo ampliado 10 vezes (o calor do Blender falha em malhas pequenas);
     - se falhar, numa cópia fechada por voxel, transferindo depois para a malha real;
     - vértices que sobram sem peso herdam do vizinho.
   - Depois, para o celular: `gltf-transform quantize` (KHR_mesh_quantization, lido direto pelo three.js), que deixa cada modelo 30% menor.
5. **No jogo:** `monta_proto3d.py` embute os `build/glb/p_Nome.glb` e deixa de fora os bonecos antigos quando os 5 existem.
   - A pose é composta sobre o repouso de cada osso.
   - O Dom fica de lado, que é o ângulo em que a textura de perfil funciona.

**O que ainda não está perfeito:**
- O rosto do Dom visto bem de frente fica borrado.
- Os cachos do Zeca e a lateral do cabelo do Bento ficam picotados.
- As costas são sintetizadas, não desenhadas.

O caminho para chegar à qualidade final é um artista retocar a textura e a malha a partir destes modelos, ou usar uma ficha de costas e de frente para o Dom.

**Licença do Hunyuan3D-2 (Tencent Hunyuan 3D 2.0 Community License):**
- Não vale na União Europeia, no Reino Unido nem na Coreia do Sul.
- Acima de 1 milhão de usuários por mês, é preciso pedir licença à Tencent.
- A Tencent não reivindica os modelos gerados.

Antes de lançar o jogo nesses lugares, troque por TRELLIS (licença MIT; precisa de NVIDIA) ou por modelagem feita à mão.
