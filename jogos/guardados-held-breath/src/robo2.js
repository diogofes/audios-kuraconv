// Robo da v2: joga do comeco ao fim. node src/robo2.js [largura altura nome]
const { chromium } = require('playwright');
const path = require('path');
const W = +process.argv[2] || 1920, H = +process.argv[3] || 837, NOME = process.argv[4] || 'pc';
const ARQ = 'file://' + path.resolve(__dirname, '../dist2/GUARDADOS_HELD_BREATH_v2.html');
const FOTOS = process.env.FOTOS || '/tmp/fotos';
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const ctx = await b.newContext({ viewport: { width: W, height: H }, hasTouch: W < 900, isMobile: W < 900 });
  const g = await ctx.newPage(); g.setDefaultTimeout(20000);
  const erros = [];
  g.on('pageerror', e => erros.push(String(e)));
  g.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  await g.goto(ARQ); await g.evaluate(() => localStorage.clear());
  let n = 0; const foto = async t => { await g.screenshot({ path: `${FOTOS}/${NOME}_${String(++n).padStart(2, '0')}_${t}.png` }); };
  const ok = (c, m) => { if (!c) erros.push('FALHOU: ' + m); else console.log('ok', m); };
  const passo = () => g.evaluate(() => JOGO.passo());
  const ve = s => g.evaluate(s => { const e = document.querySelector(s); return !!e && getComputedStyle(e).display !== 'none' && (e.classList.contains('vis') || !e.classList.contains('tela')); }, s);
  const dlg = () => g.evaluate(() => document.querySelector('#dlg').classList.contains('vis'));
  const passaDlg = async (max = 40) => { for (let i = 0; i < max; i++) { if (!(await dlg())) { await g.waitForTimeout(250); if (!(await dlg())) return; } await g.click('#dlg', { position: { x: 40, y: 40 }, force: true }); await g.waitForTimeout(90); await g.click('#dlg', { position: { x: 40, y: 40 }, force: true }).catch(() => {}); await g.waitForTimeout(120); } };
  const ate = async (p, max = 60000) => { const t0 = Date.now(); while (Date.now() - t0 < max) { if (await passo() >= p) return true; if (await dlg()) await passaDlg(); await g.waitForTimeout(250); } return false; };
  const px = (u, v) => g.evaluate(([u, v]) => JOGO.uv2px(u, v), [u, v]);
  const centro = (s, k) => g.evaluate(([s, k]) => { const r = JOGO.ALVOS[s][k]; return [r[0] + r[2] / 2, r[1] + r[3] / 2]; }, [s, k]);
  const tocaComLuz = async (s, k) => { const [u, v] = await centro(s, k); const [x, y] = await px(u, v); await g.evaluate(([x, y]) => JOGO.lamp(x, y), [x, y]); await g.evaluate(([u, v]) => JOGO.toca(u, v), [u, v]); await g.waitForTimeout(200); };
  const arrasta = async (de, para) => { await g.mouse.move(...de); await g.mouse.down(); for (let i = 1; i <= 12; i++) await g.mouse.move(de[0] + (para[0] - de[0]) * i / 12, de[1] + (para[1] - de[1]) * i / 12); await g.mouse.up(); await g.waitForTimeout(300); };
  const centroEl = async s => { const r = await (await g.$(s)).boundingBox(); return [r.x + r.width / 2, r.y + r.height / 2]; };

  await foto('capa');
  await g.click('#bComecar'); await g.waitForTimeout(1200); await foto('abertura');
  const tocando = () => g.evaluate(() => { const d = document.querySelector('#dlg'), v = d.querySelector('video'); return d.classList.contains('filme') && v.currentTime > 0.3 && !v.paused && v.readyState >= 2; });
  ok(await tocando(), 'cena do filme tocando na abertura');
  for (let i = 0; i < 30 && (await g.evaluate(() => window.JOGO_CENA)) !== 'v62-01'; i++) { await g.click('#dlg', { position: { x: 40, y: 40 }, force: true }).catch(() => {}); await g.waitForTimeout(400); }
  await g.waitForTimeout(1500); await foto('cena_vo');
  ok(await tocando(), 'cena do Vô tocando'); ok((await g.textContent('#dlg .t')) === 'De onde veio isso?' && (await g.textContent('#dlg .en')) === 'Where did it come from?', 'legenda PT e fala EN');
  await g.waitForTimeout(4500); ok(await g.evaluate(() => window.JOGO_CENA !== 'v62-01'), 'cena termina e o diálogo segue sozinho');
  await ate(1); await g.waitForTimeout(900); await foto('chegada'); await ate(2);
  await g.waitForTimeout(1500); await foto('fachada'); await passaDlg(); await g.waitForTimeout(2500); await foto('porta');
  ok(await ate(3), 'entrou na loja');
  await g.waitForTimeout(3500); await foto('loja_escuro');
  await tocaComLuz('sala1', 'perola'); await tocaComLuz('sala1', 'dom');
  // toque no escuro nao vale
  { const [u, v] = await centro('sala1', 'chave'); await g.evaluate(() => JOGO.lamp(5, 5)); await g.evaluate(([u, v]) => JOGO.toca(u, v), [u, v]); await g.waitForTimeout(300); ok(!(await g.evaluate(() => JOGO.E().achados.chave)), 'no escuro nao acha'); }
  for (const k of ['chave', 'lupa', 'caderno']) await tocaComLuz('sala1', k);
  { const [u, v] = await centro('sala1', 'apostila'); const [x, y] = await px(u, v); await g.mouse.move(x, y); await g.waitForTimeout(400); await foto('lanterna'); }
  await tocaComLuz('sala1', 'apostila');
  ok(await ate(4), 'sala 1 completa');
  await g.waitForTimeout(1800); await foto('gaveta');
  { const g0 = await centro('sala1', 'gaveta'); const alvo = await px(...g0); await arrasta(await centroEl('#arrChave'), alvo); }
  ok(await ate(5, 15000), 'chave na gaveta');
  await g.waitForTimeout(1200); await passaDlg(); await g.waitForTimeout(3500); await foto('objeto');
  // tocar: ferramenta + toque no objeto + arrastar cartao ate o campo
  await g.click('[data-f="mao"]'); await g.evaluate(() => JOGO.toca(.45, .5)); await g.waitForTimeout(700); await foto('cartao_obs');
  { const de = await centroEl('.obs'); const para = await centroEl('.campo[data-campo="material"]'); await arrasta(de, para); }
  await g.waitForTimeout(3200);
  ok(await g.evaluate(() => JOGO.E().ficha.material && JOGO.E().ficha.material.v === 'Madeira'), 'material na ficha');
  await g.click('[data-f="lupa"]'); await g.waitForTimeout(300);
  { const [x, y] = await px(.579, .275); await g.mouse.move(x, y); await g.mouse.down(); for (let i = 0; i < 40; i++) await g.mouse.move(x + (i % 2 ? 26 : -26), y + (i % 3) * 4); await g.mouse.up(); await g.waitForTimeout(500); await foto('lembranca'); }
  await g.evaluate(() => window.JOGO_OBJ()); await g.waitForTimeout(600);
  await passaDlg(); await g.waitForTimeout(500);
  await g.mouse.move(W / 2, H / 2); await g.mouse.down(); await g.waitForTimeout(1300); await foto('esquenta'); await g.waitForTimeout(1600); await g.mouse.up();
  ok(await ate(6), 'objeto investigado');
  await g.waitForTimeout(2500); await passaDlg(); await g.waitForTimeout(600); await foto('barco');
  // interrogar
  for (const [u, v] of [[.236, .44], [.414, .32]]) { await g.evaluate(([u, v]) => JOGO.toca(u, v), [u, v]); await g.waitForTimeout(400); }
  await foto('interroga');
  { const [u, v] = await centro('sala2', 'khamis'); await g.evaluate(([u, v]) => JOGO.toca(u, v), [u, v]); }
  await g.waitForTimeout(500); await passaDlg();
  ok(await ate(7), 'achou o Khamis');
  await g.waitForTimeout(800); await foto('kit');
  await tocaComLuz('sala2', 'perola'); await tocaComLuz('sala2', 'dom');
  for (const k of ['pedra', 'cesto', 'dedeiras', 'fitaam']) await tocaComLuz('sala2', k);
  ok(await ate(8), 'kit completo');
  await g.waitForTimeout(1200); await passaDlg(); await g.waitForTimeout(500); await foto('nariz');
  { const errado = await px(.62, .2); await arrasta(await centroEl('#arrF'), errado); await g.waitForTimeout(300); const nar = await px(.61, .45); await arrasta(await centroEl('#arrF'), nar); }
  await g.waitForTimeout(800); await foto('prova'); await passaDlg(); await g.waitForTimeout(6000); await passaDlg(); await g.waitForTimeout(500); await foto('puxao');
  await g.mouse.move(W / 2, H * .35); await g.mouse.down(); for (let i = 1; i <= 8; i++) await g.mouse.move(W / 2, H * .35 + H * .07 * i); await g.mouse.up();
  await g.waitForTimeout(600); await passaDlg();
  ok(await ate(9), 'prova e puxao');
  await g.waitForTimeout(2600); await passaDlg(); await g.waitForTimeout(1500);
  for (const k of ['ostra0', 'ostra1', 'ostra2']) { const [u, v] = await centro('sala3', k); await g.evaluate(([u, v]) => JOGO.toca(u, v), [u, v]); await g.waitForTimeout(150); }
  await foto('mergulho');
  await g.evaluate(() => window.JOGO_FUNDO()); await g.waitForTimeout(3000);
  ok(await ate(10, 30000), 'mergulho');
  await g.waitForTimeout(1500); await passaDlg(); await g.waitForTimeout(400); await foto('no');
  await g.click('.botao >> text=PUXAR!'); await g.waitForTimeout(300); await foto('no_cedo');
  { const P = [[.47, 0], [.465, .1], [.44, .2], [.40, .29], [.33, .32], [.26, .33], [.21, .38], [.205, .45], [.23, .5]]; let pts = []; for (const p of P) pts.push(await px(...p)); pts = pts.filter(p => p[1] > 5);
    await g.mouse.move(...pts[0]); await g.mouse.down(); for (let i = 0; i < pts.length - 1; i++) for (let t = 0; t <= 1; t += .1) await g.mouse.move(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t); await g.mouse.up(); await g.waitForTimeout(300); await foto('no_seguido');
    const c = pts[pts.length - 1]; await g.mouse.move(c[0] + 60, c[1]); await g.mouse.down(); for (let a = 0; a < Math.PI * 4.5; a += .25) await g.mouse.move(c[0] + 60 * Math.cos(a), c[1] + 60 * Math.sin(a)); await g.mouse.up(); }
  await g.waitForTimeout(2800); await foto('puxa');
  for (let i = 0; i < 20; i++) { await g.click('#dlg', { force: true }).catch(() => {}); await g.waitForTimeout(50); }
  await g.waitForTimeout(1800); await passaDlg();
  ok(await ate(11, 20000), 'no solto');
  await g.waitForTimeout(500); await foto('amanhecer'); await passaDlg();
  ok(await ate(12, 30000), 'promessa');
  for (let i = 0; i < 80 && !(await g.$('#ohCartas .cart')); i++) { if (await dlg()) await passaDlg(); await g.waitForTimeout(300); }
  await g.waitForTimeout(500); await foto('ontem_hoje');
  { const c = await (await g.$('#ohCena')).boundingBox(); await arrasta([c.x + c.width * .5, c.y + c.height * .5], [c.x + c.width * .25, c.y + c.height * .5]); await foto('regua');
    const de = await centroEl('.cart[data-i="0"]'); const para = await centroEl('.col[data-c="ficou"]'); await arrasta(de, para); await g.waitForTimeout(300); await foto('carta_errada');
    const de2 = await centroEl('#ohCartas .cart[data-i="3"]'); const para2 = await centroEl('.col[data-c="ficou"]'); await arrasta(de2, para2); await g.waitForTimeout(300); await foto('carta_certa'); }
  await g.evaluate(() => window.JOGO_OH()); await g.waitForTimeout(500);
  ok(await ate(13, 20000), 'ontem e hoje');
  await g.waitForTimeout(800); await passaDlg(); await g.waitForTimeout(600); await foto('desenho');
  { const r = await (await g.$('#cvDes')).boundingBox(); await g.mouse.move(r.x + r.width * .35, r.y + r.height * .25); await g.mouse.down(); for (let i = 0; i <= 60; i++) { const t = i / 60; await g.mouse.move(r.x + r.width * (.35 + .15 * Math.sin(t * Math.PI)), r.y + r.height * (.25 + .5 * t)); } await g.mouse.up(); }
  await g.click('#bDesPronto'); await g.waitForTimeout(3500); await foto('entrega'); await passaDlg();
  await g.waitForTimeout(1200); await foto('ficha_final'); await g.waitForTimeout(3000); await foto('fim');
  ok(await g.evaluate(() => document.querySelector('#fim').classList.contains('vis')), 'chega ao fim');
  ok(await g.evaluate(() => { const f = JOGO.E().ficha; return ['material', 'cheiro', 'marcas', 'uso', 'dono', 'folego', 'dupla', 'onde', 'guardado'].every(k => f[k] && f[k].v); }), 'ficha completa');
  ok(await g.evaluate(() => JOGO.E().ficha.uso.risca && JOGO.E().ficha.uso.risca[0] === 'Prendedor de roupa?'), 'hipotese riscada');
  ok(await g.evaluate(() => Object.keys(JOGO.E().perolas).length >= 2 && Object.keys(JOGO.E().dons).length === 2), 'extras');
  console.log(erros.length ? 'ERROS ' + JSON.stringify(erros, null, 1) : '0 ERROS');
  await b.close();
})();
