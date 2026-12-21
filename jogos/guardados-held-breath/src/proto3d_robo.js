// Robo do prototipo 3D da corda: joga os 3 mergulhos e mede desempenho. node src/proto_robo.js [w h nome]
const { chromium } = require('playwright'); const path = require('path');
const W = +process.argv[2] || 390, H = +process.argv[3] || 844, NOME = process.argv[4] || 'cel';
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, hasTouch: W < 900 });
  const g = await ctx.newPage(); const erros = []; g.on('pageerror', e => erros.push(String(e))); g.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  await g.goto('file://' + path.resolve(__dirname, '../dist3/proto3d.html'));
  const ok = (c, m) => { if (!c) erros.push('FALHOU: ' + m); else console.log('ok', m); };
  const est = () => g.evaluate(() => PROTO.est());
  const espera = async (f, max = 40000) => { const t0 = Date.now(); while (Date.now() - t0 < max) { if (await f()) return true; await g.waitForTimeout(150); } return false; };
  const ponto = async (frac = .55) => (await g.evaluate(f => { const c = PROTO.corda(); return c[Math.floor(c.length * f)]; }, frac));
  const arrasta = async (x, y, dx, dy, passos = 6, ms = 12) => { await g.mouse.move(x, y); await g.mouse.down(); for (let i = 1; i <= passos; i++) { await g.mouse.move(x + dx * i / passos, y + dy * i / passos); await g.waitForTimeout(ms); } await g.mouse.up(); };
  const foto = n => g.screenshot({ path: `/tmp/fotos/p3d_${NOME}_${n}.png` });
  const puxaAteSubir = async () => { for (let k = 0; k < 40 && (await est()) === 'sobe'; k++) { const [x, y] = await ponto(.3); await arrasta(x, Math.max(10, y), 0, H * .22, 6, 16); } };
  await g.waitForFunction(() => window.PROTO && PROTO.pronto(), null, {timeout: 60000}); await g.waitForTimeout(1500); await foto('0_intro');
  await g.mouse.click(W / 2, H * .5);
  ok(await espera(async () => (await est()) === 'coleta'), 'mergulhador desceu e está coletando'); await foto('1_coleta');
  let [x, y] = await ponto(); await arrasta(x, y, 0, H * .15);
  ok((await est()) === 'coleta', 'puxar cedo não tira o mergulhador do fundo');
  ok(await espera(async () => (await est()) === 'pedido'), 'mergulhador dá o puxão'); await foto('2_pedido');
  [x, y] = await ponto(); await arrasta(x, y, 0, H * .15);
  ok((await est()) === 'sobe', 'puxão do jogador começa a subida'); await g.waitForTimeout(300); await foto('3_sobe');
  await puxaAteSubir();
  ok(await espera(async () => (await g.evaluate(() => PROTO.fase())) === 2, 12000), 'mergulho 1 completo, começa o 2');
  ok(await espera(async () => (await est()) === 'coleta'), 'mergulho 2 no fundo');
  await espera(async () => (await est()) === 'pedido', 30000); await foto('4_ondas_pedido');
  [x, y] = await ponto(); await arrasta(x, y, 0, H * .15); await puxaAteSubir();
  ok(await espera(async () => (await g.evaluate(() => PROTO.fase())) === 3, 12000), 'mergulho 2 completo, começa o 3');
  ok(await espera(async () => (await est()) === 'pedido', 40000), 'mergulho 3: pedido');
  [x, y] = await ponto(); await arrasta(x, y, 0, H * .15);
  ok((await est()) === 'preso', 'no 3º mergulho a corda enrosca'); await g.waitForTimeout(1200); await foto('5_preso');
  if (!(await g.evaluate(() => PROTO.enrosco()))) { console.log(erros.join('\n')); await b.close(); process.exit(1); }
  const [ex, ey] = await g.evaluate(() => PROTO.enrosco()); const [px, py] = await g.evaluate(() => PROTO.pedra());
  const vx = ex - px, vy = ey - py, n = Math.hypot(vx, vy) || 1;
  await arrasta(ex, ey, vx / n * 160, vy / n * 160 - 60, 14, 25);
  ok((await est()) === 'pedido', 'tirou a volta da pedra'); await foto('6_solto');
  [x, y] = await ponto(); await arrasta(x, y, 0, H * .15); await puxaAteSubir();
  ok(await espera(async () => (await est()) === 'fim', 12000), 'resgate completo'); await foto('7_fim');
  if (process.env.RAPIDO) { console.log(erros.filter(e => e.startsWith("FALHOU")).join("\n") || "todas as checagens passaram"); console.log(erros.length ? 'ERROS '+JSON.stringify(erros) : '0 ERROS'); await b.close(); return; }
  console.log('estrelas', await g.evaluate(() => PROTO.estrelas()));
  // desempenho com CPU 1x, 4x e 6x (aproximação de celular intermediário e fraco)
  const cdp = await ctx.newCDPSession(g);
  for (const r of [1, 4, 6]) { await cdp.send('Emulation.setCPUThrottlingRate', { rate: r }); await g.evaluate(() => { PROTO.mergulho(2); }); await g.waitForTimeout(r === 1 ? 6000 : 9000); const p = await g.evaluate(() => PERF.ultimo); console.log(`CPU ${r}x:`, JSON.stringify(p)); }
  console.log(erros.length ? 'ERROS ' + JSON.stringify(erros, null, 1) : '0 ERROS'); await b.close();
})();
