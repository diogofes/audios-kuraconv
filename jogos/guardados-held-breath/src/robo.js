// Robo que joga do comeco ao fim e tira fotos. node src/robo.js [largura altura nome]
const { chromium } = require('playwright');
const path = require('path');
const W = +process.argv[2] || 1920, H = +process.argv[3] || 837, NOME = process.argv[4] || 'pc';
const ARQ = 'file://' + path.resolve(__dirname, '../dist/GUARDADOS_HELD_BREATH.html');
const FOTOS = process.env.FOTOS || '/tmp/fotos';
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: W, height: H }, hasTouch: W < 900, isMobile: W < 900 });
  const g = await ctx.newPage();
  const erros = [];
  g.on('pageerror', e => erros.push(String(e)));
  g.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  await g.goto(ARQ);
  await g.evaluate(() => localStorage.clear());
  let n = 0; const foto = async (t) => { await g.screenshot({ path: `${FOTOS}/${NOME}_${String(++n).padStart(2, '0')}_${t}.png` }); };
  const ok = (c, msg) => { if (!c) erros.push('FALHOU: ' + msg); else console.log('ok', msg); };
  const passo = () => g.evaluate(() => JOGO.E().passo);
  const dialogoVisivel = () => g.evaluate(() => document.querySelector('#dialogo').classList.contains('vis'));
  const passaDialogo = async (max = 30) => { for (let i = 0; i < max && await dialogoVisivel(); i++) { await g.click('#dialogo .caixa'); await g.waitForTimeout(120); } };
  const tocaAlvo = async (sala, k) => { await g.evaluate(([s, k]) => { const r = JOGO.ALVOS[s][k]; JOGO.toca(r[0] + r[2] / 2, r[1] + r[3] / 2); }, [sala, k]); await g.waitForTimeout(150); };
  await foto('capa');
  await g.click('#bComecar'); await g.waitForTimeout(600); await foto('chegada');
  await passaDialogo();
  ok(await passo() === 1, 'abertura termina');
  await g.waitForTimeout(400); await foto('sala1');
  // toque errado nao quebra
  await g.evaluate(() => JOGO.toca(.02, .02));
  await tocaAlvo('sala1', 'perola'); await tocaAlvo('sala1', 'dom');
  for (const k of ['lupa', 'chave', 'caderno']) await tocaAlvo('sala1', k);
  await foto('sala1_quase');
  await tocaAlvo('sala1', 'apostila'); await g.waitForTimeout(2600);
  ok(await passo() === 2, 'sala 1 completa');
  await tocaAlvo('sala1', 'gaveta'); await g.waitForTimeout(2600);
  await foto('close_dialogo'); await passaDialogo();
  await g.waitForTimeout(500); await foto('esfrega');
  // esfrega de verdade a primeira marca com o mouse
  const p = await g.evaluate(() => { const V = JOGO.V(); return [V.tx + .579 * 2560 * V.s, V.ty + .275 * 1429 * V.s]; });
  await g.mouse.move(p[0], p[1]); await g.mouse.down();
  for (let i = 0; i < 40; i++) await g.mouse.move(p[0] + (i % 2 ? 30 : -30), p[1] + (i % 3) * 5);
  await g.mouse.up(); await g.waitForTimeout(300); await foto('esfrega_1');
  await g.evaluate(() => window.JOGO_ESFREGA.pronto()); await g.waitForTimeout(300);
  await g.mouse.move(W / 2, H / 2); await g.mouse.down(); await g.waitForTimeout(1300); await foto('segura'); await g.waitForTimeout(1600); await g.mouse.up();
  await g.waitForTimeout(1500);
  ok(await passo() === 4, 'objeto acorda');
  await foto('sala2_dialogo'); await passaDialogo(); await g.waitForTimeout(400); await foto('khamis_pistas');
  await tocaAlvo('sala2', 'khamis'); await g.waitForTimeout(2600); await passaDialogo();
  ok(await passo() === 5, 'achou o Khamis');
  await g.waitForTimeout(400); await foto('kit');
  await tocaAlvo('sala2', 'perola'); await tocaAlvo('sala2', 'dom');
  for (const k of ['pedra', 'cesto', 'dedeiras', 'fitaam']) await tocaAlvo('sala2', k);
  await g.waitForTimeout(2600); await passaDialogo(); await g.waitForTimeout(300); await foto('puxoes');
  // tres puxoes: errado
  for (let i = 0; i < 3; i++) { await g.mouse.click(W / 2, H / 2); await g.waitForTimeout(150); }
  await g.waitForTimeout(1600); await foto('puxoes_errado');
  for (let i = 0; i < 4; i++) { await g.mouse.click(W / 2, H / 2); await g.waitForTimeout(150); }
  await g.waitForTimeout(1600); await passaDialogo();
  ok(await passo() === 6, 'codigo da corda');
  await passaDialogo(); await g.waitForTimeout(800); await foto('mergulho');
  for (const k of ['ostra0', 'ostra1', 'ostra2']) await tocaAlvo('sala3', k);
  await tocaAlvo('sala3', 'perola');
  await g.waitForTimeout(400); await foto('mergulho_3');
  for (const k of ['ostra3', 'ostra4']) await tocaAlvo('sala3', k);
  for (let i = 0; i < 4; i++) { await g.evaluate(() => JOGO.toca(.532, .2)); await g.waitForTimeout(120); }
  await g.waitForTimeout(4200); await passaDialogo();
  ok(await passo() === 7, 'mergulho');
  await g.waitForTimeout(600); await foto('no_dialogo'); await passaDialogo(); await g.waitForTimeout(300); await foto('no');
  // puxar antes de olhar
  await g.click('.botao >> text=PUXAR!'); await g.waitForTimeout(400); await foto('no_puxou_cedo');
  // segue a corda de verdade
  const pts = await g.evaluate(() => { const V = JOGO.V(); const P = [[.47,0],[.465,.1],[.44,.2],[.40,.29],[.33,.32],[.26,.33],[.21,.38],[.205,.45],[.23,.5]]; return P.map(p => [V.tx + p[0] * 2560 * V.s, V.ty + p[1] * 1429 * V.s]); });
  await g.mouse.move(...pts[0]); await g.mouse.down();
  for (let i = 0; i < pts.length - 1; i++) for (let t = 0; t <= 1; t += .1) await g.mouse.move(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t);
  await g.mouse.up(); await g.waitForTimeout(300); await foto('no_seguido');
  // voltinhas de verdade
  const c = pts[pts.length - 1]; await g.mouse.move(c[0] + 60, c[1]); await g.mouse.down();
  for (let a = 0; a < Math.PI * 4.4; a += .3) await g.mouse.move(c[0] + 60 * Math.cos(a), c[1] + 60 * Math.sin(a));
  await g.mouse.up(); await g.waitForTimeout(2800);
  await foto('puxa_todos');
  for (let i = 0; i < 18; i++) { await g.click('#dialogo'); await g.waitForTimeout(60); }
  await g.waitForTimeout(1800); await passaDialogo();
  ok(await passo() === 8, 'no e puxada');
  await g.waitForTimeout(300); await foto('amanhecer'); await passaDialogo(); await g.waitForTimeout(1500);
  await passaDialogo(); await g.waitForTimeout(500); await foto('desenho');
  const cv = await g.$('#cvDes'); const bb = await cv.boundingBox();
  await g.mouse.move(bb.x + bb.width * .35, bb.y + bb.height * .25); await g.mouse.down();
  for (let i = 0; i <= 60; i++) { const t = i / 60; await g.mouse.move(bb.x + bb.width * (.35 + .15 * Math.sin(t * Math.PI)), bb.y + bb.height * (.25 + .5 * t)); }
  for (let i = 0; i <= 30; i++) { const t = i / 30; await g.mouse.move(bb.x + bb.width * (.5 + .15 * t), bb.y + bb.height * (.75 - .5 * t)); }
  await g.mouse.up(); await foto('desenhou');
  await g.click('#bDesPronto'); await g.waitForTimeout(700); await foto('entrega');
  await passaDialogo(); await g.waitForTimeout(800); await foto('fim');
  ok(await g.evaluate(() => document.querySelector('#fim').classList.contains('vis')), 'chega ao fim');
  ok(await g.evaluate(() => Object.keys(JOGO.E().perolas).length === 3 && Object.keys(JOGO.E().dons).length === 2), 'extras contados');
  console.log(erros.length ? 'ERROS ' + JSON.stringify(erros, null, 1) : '0 ERROS');
  await b.close();
})();
