/* Regressionstest zum Fehler vom 24.11. und 10.12.2026: Personenwechsel auf einem
   Gerät hat den lokalen Stand unter fremdem Namen gespeichert.
   Nur lokal ausführen: node test/personenwechsel.cjs  (Server: node test/dev-server.mjs) */
const { chromium, devices } = require("playwright");
const B = "http://localhost:8888/";
let ok = 0, nok = 0; const fehler = [];
const pruefe = (t, b, i) => { b ? ok++ : nok++; console.log((b ? "  OK   " : "  FEHLT ") + t + (i !== undefined ? "  (" + i + ")" : "")); };
const K = (n) => "frei-" + n.toLowerCase().replace(/[^a-z0-9]+/g, "-");
(async () => {
  const browser = await chromium.launch();
  const api = async (p, q) => (await p.request.get(B + "api?" + q)).json();
  const post = async (p, o) => (await p.request.post(B + "api", { data: JSON.stringify(o), headers: { "content-type": "text/plain" } })).json();
  async function geraet(label, g) {
    const ctx = await browser.newContext(g || { viewport: { width: 1200, height: 900 } });
    const p = await ctx.newPage();
    p.on("pageerror", (e) => fehler.push(label + ": " + e.message));
    p.on("dialog", (d) => d.accept());
    await p.goto(B);
    await p.waitForFunction(() => document.getElementById("statusband").hidden === true, null, { timeout: 20000 });
    return p;
  }
  async function alsName(p, name) {
    await p.selectOption("#personWahl", "andere");
    await p.fill("#kuerzelFeld", name);
    await p.locator("#kuerzelFeld").blur();
    await p.waitForTimeout(2500);
  }
  const tag = async (p, n) => { await p.locator("#tage button").nth(n).click(); await p.waitForTimeout(250); };
  const tippe = async (p, re) => { await p.getByRole("button", { name: re }).first().click(); await p.waitForTimeout(600);
    await p.evaluate(() => typeof Effekt !== "undefined" && Effekt.schliesse()); };
  const stand = async (p, k) => (await api(p, "action=stand")).stand.find((s) => s.kennung === k);
  const warte = async (p, k, f) => { for (let i = 0; i < 25; i++) { const s = await stand(p, k); if (s && f(s)) return s; await p.waitForTimeout(600); } return stand(p, k); };

  console.log("1) Personenwechsel auf einem Gerät (Fall Anja/Dominic/Joel)");
  const dora = await geraet("Dora");
  await alsName(dora, "Test Dora");
  await tag(dora, 0); await tippe(dora, /öffentlichen Verkehr/); await tippe(dora, /Keine Geschäftsreise/);
  const sD = await warte(dora, K("Test Dora"), (s) => s.oeko === 6);
  const emil = await geraet("Emil");
  await alsName(emil, "Test Emil");
  await tag(emil, 0); await tippe(emil, /Zu Fuss oder mit dem Velo/); await tippe(emil, /Ohne eigenes Auto/);
  await tag(emil, 1); await tippe(emil, /Zu Fuss oder mit dem Velo/); await tippe(emil, /Keine Geschäftsreise/);
  const sE = await warte(emil, K("Test Emil"), (s) => s.tage === 2);
  pruefe("Ausgangslage: Dora 6 P / 1 Tag, Emil 14 P / 2 Tage", sD.oeko === 6 && sE.oeko === 14 && sE.tage === 2, sD.oeko + " / " + sE.oeko);
  // Doras Gerät wechselt auf Emil (wie am 24.11. auf Anja)
  await alsName(dora, "Test Emil");
  await dora.waitForTimeout(1500);
  const sE2 = await stand(dora, K("Test Emil")), sD2 = await stand(dora, K("Test Dora"));
  pruefe("Emils Stand bleibt unverändert", sE2.oeko === 14 && sE2.tage === 2, sE2.oeko + " P / " + sE2.tage + " T");
  pruefe("Doras Stand bleibt unverändert", sD2.oeko === 6 && sD2.tage === 1, sD2.oeko + " P");
  pruefe("Doras Gerät zeigt jetzt Emils Stand", (await dora.textContent("#bTage")).trim() === "2" && (await dora.textContent("#bTotal")).trim() === "14");
  const sich = (await api(dora, "action=sicherungen&kennung=" + K("Test Dora"))).sicherungen;
  pruefe("Doras lokaler Stand wurde vor dem Wechsel gesichert", sich.some((x) => x.grund === "personenwechsel"), sich.map((x) => x.grund).join(", "));
  await alsName(dora, "Test Dora");
  pruefe("Zurück zu Dora: wieder ihr Stand", (await dora.textContent("#bTotal")).trim() === "6");
  pruefe("Emil auch nach dem Zurückwechseln unverändert", (await stand(dora, K("Test Emil"))).oeko === 14);
  // Wechsel über die Teamliste (Auswahlfeld) statt freien Namen
  await dora.selectOption("#personWahl", "lena");
  await dora.waitForTimeout(2000);
  const lena = await stand(dora, "lena");
  pruefe("Wechsel auf Lena über die Liste: Lena bekommt Doras Daten nicht", !lena || lena.oeko === 0, lena ? lena.oeko + " P" : "kein Eintrag");

  console.log("2) Rückfrage bei verschiedenem Stand (Fall: Joel auf dem Handy)");
  const fritz = await geraet("Fritz", devices["iPhone 13"]);
  await alsName(fritz, "Test Fritz");
  await tag(fritz, 0); await tippe(fritz, /öffentlichen Verkehr/); await tippe(fritz, /Keine Geschäftsreise/); await tippe(fritz, /Fleischlos/);
  await warte(fritz, K("Test Fritz"), (s) => s.oeko === 9);
  // Server wird von «anderswo» mit fremden Daten überschrieben (wie am 10.12.)
  await post(fritz, { action: "stand", kennung: K("Test Fritz"), name: "Test Fritz", person: "", tage: 2, oeko: 4, sozial: 0, woche: 0, schnitt: 2,
    zeit: Date.now() + 1000, daten: { "2026-11-09": { weg: ["auto"], dienst: "keine" }, "2026-11-10": { weg: ["auto"], dienst: "keine" } } });
  await fritz.reload();
  await fritz.waitForSelector("#konflikt:not([hidden])", { timeout: 15000 }).catch(() => {});
  pruefe("Rückfrage erscheint", await fritz.isVisible("#konflikt"), (await fritz.textContent("#konfliktGeraet")).trim());
  await fritz.screenshot({ path: __dirname + "/out/konflikt.png" });
  await fritz.click("#konfliktGeraet");
  const sF = await warte(fritz, K("Test Fritz"), (s) => s.oeko === 9);
  pruefe("«Stand dieses Geräts» stellt den echten Stand wieder her (9 P, 1 Tag)", sF.oeko === 9 && sF.tage === 1, sF.oeko + " P / " + sF.tage + " T");
  const sichF = (await api(fritz, "action=sicherungen&kennung=" + K("Test Fritz"))).sicherungen;
  pruefe("Der überschriebene Serverstand ist als Sicherung erhalten", sichF.some((x) => x.grund === "konflikt-server"));
  await fritz.reload(); await fritz.waitForTimeout(2500);
  pruefe("Nach Neuladen keine Rückfrage mehr", await fritz.isHidden("#konflikt"));

  console.log("3) Vollständigerer Stand gewinnt ohne Rückfrage (Handy und Laptop)");
  const gina = await geraet("Gina Handy", devices["Pixel 7"]);
  await alsName(gina, "Test Gina");
  await tag(gina, 0); await tippe(gina, /öffentlichen Verkehr/);
  await warte(gina, K("Test Gina"), (s) => s.tage === 1);
  const gina2 = await geraet("Gina Laptop");
  await alsName(gina2, "Test Gina");
  await tag(gina2, 1); await tippe(gina2, /Zu Fuss oder mit dem Velo/);
  await warte(gina2, K("Test Gina"), (s) => s.tage === 2);
  await gina.reload(); await gina.waitForTimeout(2500);
  pruefe("Handy übernimmt still den vollständigeren Stand (2 Tage)", (await gina.isHidden("#konflikt")) && (await gina.textContent("#bTage")).trim() === "2");

  console.log("4) Von Hand wiederhergestellter Stand hat Vorrang (Fall Joel)");
  // Fritz' Gerät hat 1 Tag; Server bekommt einen wiederhergestellten Stand mit 2 Tagen
  await post(fritz, { action: "stand", kennung: K("Test Fritz"), name: "Test Fritz", person: "", tage: 2, oeko: 20, sozial: 0, woche: 0, schnitt: 10,
    zeit: Date.now() + 1000, wiederhergestellt: true,
    daten: { "2026-11-09": { weg: ["oev"], dienst: "keine", essen: ["vegi"], buero: ["aus", "druck"] },
             "2026-11-10": { weg: ["oev"], dienst: "keine", essen: ["vegi"], buero: ["aus", "druck"] } } });
  await fritz.reload(); await fritz.waitForTimeout(3000);
  pruefe("Keine Rückfrage, Gerät übernimmt den wiederhergestellten Stand", (await fritz.isHidden("#konflikt")) && (await fritz.textContent("#bTotal")).trim() === "20",
    (await fritz.textContent("#bTotal")).trim() + " P");
  const sichW = (await api(fritz, "action=sicherungen&kennung=" + K("Test Fritz"))).sicherungen;
  pruefe("Alter Gerätestand vorher gesichert", sichW.some((x) => x.grund === "vor-wiederherstellung"));

  for (const k of ["Test Dora", "Test Emil", "Test Fritz", "Test Gina"].map(K).concat(["lena"]))
    await post(gina, { action: "standWeg", kennung: k });
  console.log("JS-Fehler: " + (fehler.length ? fehler.join(" | ") : "keine"));
  console.log("ERGEBNIS: " + ok + " bestanden, " + nok + " nicht bestanden");
  await browser.close(); process.exit(nok || fehler.length ? 1 : 0);
})().catch((e) => { console.error("ABBRUCH: " + e.message); process.exit(2); });
