"""Baut public/index.html aus der bestehenden Artifact-Fassung der Challenge.

Aufruf:  python3 tools/baue_seite.py tools/quelle-artifact.html

Die Quelle ist die Seite, wie sie als Claude-Artifact publiziert war. Das Skript
entfernt die Artifact-Hülle, stellt den Speicher auf die eigene Netlify-Funktion
(/api) um und ergänzt Foto-Upload im Register «Tag», Bildbeschreibung,
Abgleich über mehrere Geräte und den CSV-Export. Jede Ersetzung muss genau
einmal passen, sonst bricht das Skript ab.
"""
import sys, pathlib

quelle = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
ziel = pathlib.Path(__file__).resolve().parent.parent / "public" / "index.html"

# ---------------------------------------------------------------- Hülle weg
start = quelle.index("<!DOCTYPE html>")
ende = quelle.rindex("</html>", 0, quelle.rindex("</body></html>")) + len("</html>")
s = quelle[start:ende] + "\n"


def ersetze(alt, neu, n=1):
    global s
    gefunden = s.count(alt)
    if gefunden != n:
        sys.exit(f"Ersetzung passt {gefunden}x statt {n}x:\n{alt[:160]}")
    s = s.replace(alt, neu)


# ------------------------------------------------------------------- Kopf
ersetze('<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        '<meta name="robots" content="noindex, nofollow">\n'
        '<meta name="theme-color" content="#2A6BB4">\n'
        '<meta name="apple-mobile-web-app-capable" content="yes">\n'
        '<meta name="apple-mobile-web-app-title" content="ZT Challenge">\n'
        '<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 '
        'viewBox=%220 0 32 30%22%3E%3Cpath fill=%22%2317A600%22 d=%22M16 29C6 21 0 15 0 8.5 0 3.8 3.6 0 '
        '8.2 0c3.2 0 5.9 1.9 7.8 4.6C17.9 1.9 20.6 0 23.8 0 28.4 0 32 3.8 32 8.5 32 15 26 21 16 29z%22/%3E'
        '%3C/svg%3E">')

# ------------------------------------------------------------ CSS-Zusätze
ersetze(".uploadmeldung{font-size:13px;margin:12px 0 0;min-height:18px}",
        ".uploadmeldung{font-size:13px;margin:12px 0 0;min-height:18px}\n"
        ".bildtext{display:block;width:100%;max-width:420px;margin:0 auto 14px;padding:11px 13px;"
        "border:1px solid var(--linie);border-radius:10px;font:inherit;font-size:16px;background:#fff}\n"
        ".fotoschnell{border:1px solid var(--linie);border-radius:var(--r);padding:16px 18px}\n"
        ".fotoschnell h2{font-size:17px;margin:0 0 6px}\n"
        ".fotoschnell p{font-size:13px;color:#5C5C5C;margin:0 0 12px}\n"
        ".fotoschnell .knopf{width:100%}\n"
        ".fotoschnell input[type=file]{position:absolute;width:1px;height:1px;opacity:0;pointer-events:none}\n"
        ".fotoschnell .uploadmeldung{margin-top:10px}\n"
        ".bildkachel .unten i{display:block;font-style:normal;margin:2px 0 1px;color:var(--schwarz)}\n"
        ".exportzeile{margin:26px 0 0;font-size:13px;color:#5C5C5C}\n"
        ".exportzeile a{color:inherit}\n"
        "figure.bildkachel{margin:0}")

# ------------------------------------------------- Foto-Kachel im Register Tag
ersetze('      <section class="bilanz">\n        <h2>Mein Stand</h2>',
        '      <section class="fotoschnell" id="fotoschnell">\n'
        '        <h2>Foto dazu?</h2>\n'
        '        <p>Gerade etwas Nachhaltiges gemacht? Knipsen und hochladen, es landet sofort im Register «Bilder».</p>\n'
        '        <button class="knopf" id="fotoTag" type="button">Foto aufnehmen oder wählen</button>\n'
        '        <input type="file" id="fotoTagFeld" accept="image/*">\n'
        '        <p class="uploadmeldung" id="fotoTagMeldung" aria-live="polite"></p>\n'
        '      </section>\n\n'
        '      <section class="bilanz">\n        <h2>Mein Stand</h2>')

# ---------------------------------------- Bildbeschreibung im Register Bilder
ersetze('    <button class="knopf" id="bildWaehlen" type="button">Bild hinzufügen</button>',
        '    <input class="bildtext" id="bildText" type="text" maxlength="120" '
        'placeholder="Was zeigt das Bild? (freiwillig)" aria-label="Was zeigt das Bild?">\n'
        '    <button class="knopf" id="bildWaehlen" type="button">Bild hinzufügen</button>')
ersetze('    <p class="uploadmeldung" id="uploadmeldung"></p>',
        '    <p class="uploadmeldung" id="uploadmeldung" aria-live="polite"></p>')
ersetze('Auf dem Handy öffnet sich direkt die Kamera.',
        'Auf dem Handy kannst du direkt fotografieren oder ein Bild aus der Galerie wählen.')

# ------------------------------------------------------- Export für Joel
ersetze('  <p class="rangtrenner" id="rangtrenner" hidden></p>\n</div>',
        '  <p class="rangtrenner" id="rangtrenner" hidden></p>\n'
        '  <p class="exportzeile">Für die Auswertung: <a href="/api?action=export" download>Stand als Tabelle '
        '(CSV) herunterladen</a></p>\n</div>')

# ----------------------------------------------------------- Speicher-Adresse
a = s.index("var API_URL = (function(){")
b = s.index("})();", a) + len("})();")
s = s[:a] + 'var API_URL = "/api";   /* eigene Netlify-Funktion, siehe netlify/functions/api.mjs */' + s[b:]
ersetze('  if(/^https:\\/\\/script\\.google(usercontent)?\\.com\\//.test(u)) return u;',
        '  if(u === "/api") return u;')

ersetze('    return fetch(u, {method:"GET"}).then(function(a){ return a.json(); });',
        '    return fetch(u, {method:"GET", cache:"no-store"}).then(function(a){ return a.json(); });')

# ------------------------------------------- Lokaler Speicher kennt die Zeit
ersetze('  var modus="lokal", daten={}, db=null, uid=null, kuerzel="", person="";',
        '  var modus="lokal", daten={}, db=null, uid=null, kuerzel="", person="", zeit=0;')
ersetze('daten = roh.tage || {}; kuerzel = roh.kuerzel || ""; person = roh.person || "";',
        'daten = roh.tage || {}; kuerzel = roh.kuerzel || ""; person = roh.person || ""; zeit = +roh.zeit || 0;')
ersetze('      JSON.stringify({tage:daten, kuerzel:kuerzel, person:person})); }',
        '      JSON.stringify({tage:daten, kuerzel:kuerzel, person:person, zeit:zeit})); }')

# Beim Start: eigenen Stand vom Server holen (anderes Gerät, Cache geleert)
ersetze('        if(probe && probe.ok){ modus="api"; return; }',
        '        if(probe && probe.ok){ modus="api"; await holeEigene(); return; }')

ersetze('  /* Kennung ohne Konto: die gewählte Person, sonst der eingetippte Name.',
        '  function hatEintraege(d){\n'
        '    return Object.keys(d||{}).some(function(k){ return k!=="wochen" && d[k] && Object.keys(d[k]).length; });\n'
        '  }\n'
        '  /* Holt den eigenen Stand vom Server. Übernimmt ihn, wenn er neuer ist als der\n'
        '     lokale oder wenn hier noch nichts erfasst ist. So geht nichts verloren, wenn\n'
        '     jemand am Handy und am Computer abwechselt. */\n'
        '  async function holeEigene(){\n'
        '    if(modus!=="api") return false;\n'
        '    var k = kennung(); if(!k) return false;\n'
        '    try{\n'
        '      var a = await Netz.holen("action=mein&kennung="+encodeURIComponent(k));\n'
        '      if(a && a.ok && a.daten && hatEintraege(a.daten) && (!hatEintraege(daten) || (+a.zeit||0) > zeit)){\n'
        '        daten = a.daten; zeit = +a.zeit||0; lokalSichern(); return true;\n'
        '      }\n'
        '    }catch(e){}\n'
        '    return false;\n'
        '  }\n\n'
        '  /* Kennung ohne Konto: die gewählte Person, sonst der eingetippte Name.')

ersetze('  async function sichern(){\n    lokalSichern();',
        '  async function sichern(){\n    zeit = Date.now();\n    lokalSichern();')
ersetze('          tage:b2.tage, oeko:b2.total, sozial:b2.sozial, woche:b2.woche,\n'
        '          schnitt: b2.tage ? Math.round(b2.total/b2.tage*10)/10 : 0});',
        '          tage:b2.tage, oeko:b2.total, sozial:b2.sozial, woche:b2.woche,\n'
        '          schnitt: b2.tage ? Math.round(b2.total/b2.tage*10)/10 : 0,\n'
        '          daten: daten, zeit: zeit});')
ersetze('    start:start, sichern:sichern,',
        '    start:start, sichern:sichern, holeEigene:holeEigene,')

# Personenwahl: zuerst den Stand dieser Person holen, dann erst speichern,
# sonst würde ein leeres neues Gerät den Stand auf dem Server überschreiben.
ersetze('''    Speicher.person = ""; if(v!=="andere") Speicher.kuerzel = "";
  }
  Speicher.sichern(); zeigeKuerzel(); zeigGespeichert();
  if(v==="andere") feld.focus();
});''', '''    Speicher.person = ""; if(v!=="andere") Speicher.kuerzel = "";
  }
  if(v==="andere"){ feld.hidden=false; feld.value=""; feld.focus(); return; }
  zeigeKuerzel();
  Speicher.holeEigene().then(function(neu){
    if(neu){ baueTage(); baueKarten(); baueWochen(); aktualisiere(false); }
    Speicher.sichern(); zeigGespeichert();
  });
});''')

# ------------------------------------------------------------ Bilder
ersetze('''  function meldung(t, fehler){
    var el=document.getElementById("uploadmeldung");
    el.textContent=t||""; el.style.color = fehler ? "#B00000" : "#5C5C5C";
  }''', '''  function meldung(t, fehler){
    ["uploadmeldung","fotoTagMeldung"].forEach(function(id){
      var el=document.getElementById(id); if(!el) return;
      el.textContent=t||""; el.style.color = fehler ? "#B00000" : "#5C5C5C";
    });
  }''')

# Bessere Qualität für die Collage, Netlify trägt grössere Bilder
ersetze('  var GRENZE = 170000;', '  var GRENZE = 600000;')
ersetze('          var kante = 1280;', '          var kante = 1600;')
ersetze('            if(q > 0.45) return versuch(k, q-0.12);\n'
        '            if(k > 520) return versuch(Math.round(k*0.78), 0.74);',
        '            if(q > 0.5) return versuch(k, q-0.1);\n'
        '            if(k > 640) return versuch(Math.round(k*0.8), 0.8);')
ersetze('          var daten = versuch(kante, 0.80);', '          var daten = versuch(kante, 0.84);')

ersetze('''    if(Speicher.modus==="api" && !Speicher.kennung()){
      meldung("Wähle dich zuerst oben bei «Ich bin» aus, dann kannst du Bilder hochladen.", true);
      return;
    }''', '''    if(Speicher.modus==="api" && !Speicher.kennung()){
      meldung("Wähle dich zuerst oben bei «Ich bin» aus, dann kannst du Bilder hochladen.", true);
      try{ document.getElementById("personWahl").focus(); }catch(e){}
      return;
    }''')
ersetze('    var gut=0, schlecht=0;\n', '    var gut=0, schlecht=0, grund="";\n'
        '    var beschreibung = (document.getElementById("bildText")||{}).value || "";\n')
ersetze('          var a = await Netz.senden({action:"bild", kennung:Speicher.kennung(), name:wer, jpg:daten});\n'
        '          if(!a || !a.ok) throw new Error("api");',
        '          var a = await Netz.senden({action:"bild", kennung:Speicher.kennung(), name:wer, jpg:daten,\n'
        '                                     text: beschreibung.trim().slice(0,120)});\n'
        '          if(!a || !a.ok) throw new Error(a && a.fehler==="voll" ? "voll" : "api");')
ersetze('      }catch(e){ schlecht++; }\n    }\n    balken(1);',
        '      }catch(e){ schlecht++; grund = e && e.message; }\n    }\n    balken(1);')
ersetze('''    meldung(schlecht
      ? (gut+" hochgeladen, "+schlecht+" nicht. Probiere es bei den übrigen nochmals.")''',
        '''    if(gut){ var bt=document.getElementById("bildText"); if(bt) bt.value=""; }
    if(schlecht && !gut){
      meldung(grund==="bild" || grund==="lesen"
        ? "Dieses Bildformat kann der Browser nicht lesen (zum Beispiel HEIC am Computer). Bitte als JPG speichern oder direkt am Handy hochladen."
        : grund==="voll" ? "Der Bilderspeicher ist voll. Melde dich bei Joel."
        : "Das Hochladen hat nicht geklappt. Prüfe die Verbindung und versuche es nochmals.", true);
      return;
    }
    meldung(schlecht
      ? (gut+" hochgeladen, "+schlecht+" nicht. Probiere es bei den übrigen nochmals.")''')

ersetze('      if(Speicher.modus==="api"){ await Netz.senden({action:"bildWeg", id:id}); await frischBilder(); }',
        '      if(Speicher.modus==="api"){\n'
        '        var r = await Netz.senden({action:"bildWeg", id:id, kennung:Speicher.kennung()});\n'
        '        if(!r || !r.ok) throw new Error("weg");\n'
        '        await frischBilder();\n'
        '      }')
ersetze('''        return {id:w.id, uid:w.kennung, kuerzel:w.name||"ohne Namen", person:"",
                zeit:+w.zeit||0, jpg:""};''',
        '''        return {id:w.id, uid:w.kennung, kuerzel:w.name||"ohne Namen", person:"",
                zeit:+w.zeit||0, jpg:"", text:w.text||""};''')
ersetze("""        + '<figcaption class="unten"><b>'+sicher(e.kuerzel)+'</b><span>'+wann+'</span></figcaption></figure>';""",
        """        + '<figcaption class="unten"><b>'+sicher(e.kuerzel)+'</b>'
        + (e.text ? '<i>'+sicher(e.text)+'</i>' : '')
        + '<span>'+wann+'</span></figcaption></figure>';""")
# Bild nur einsetzen, wenn es wirklich ein JPEG ist; sonst Platzhalter
ersetze("""        + '<img src="'+e.jpg+'" alt="">'""",
        """        + (/^data:image\\/jpeg;base64,[A-Za-z0-9+\\/=]+$/.test(e.jpg||"")
            ? '<img src="'+e.jpg+'" alt="'+sicher(e.text||("Bild von "+e.kuerzel))+'">'
            : '<div class="platzhalter"></div>')""")

# Häufiger nachschauen, damit es sich live anfühlt
ersetze('      bildUhr = setInterval(function(){ if(!document.hidden) frischBilder(); }, 30000);',
        '      bildUhr = setInterval(function(){ if(!document.hidden) frischBilder(); }, 15000);')
ersetze('''      uhr = setInterval(function(){
        if(!document.hidden) frisch();
      }, 20000);''', '''      uhr = setInterval(function(){
        if(!document.hidden) frisch();
      }, 15000);
      document.addEventListener("visibilitychange", function(){ if(!document.hidden) frisch(); });''')

# Foto-Knopf im Register Tag verdrahten
ersetze('''    document.getElementById("collageBauen").addEventListener("click", collage);''',
        '''    var feldTag = document.getElementById("fotoTagFeld");
    document.getElementById("fotoTag").addEventListener("click", function(){ feldTag.click(); });
    feldTag.addEventListener("change", function(){
      var f = this.files; hochladen(f).then(function(){ starte(); }); this.value="";
    });
    document.getElementById("collageBauen").addEventListener("click", collage);''')
ersetze('''    document.getElementById("bildWaehlen").disabled = true;''',
        '''    document.getElementById("bildWaehlen").disabled = true;
    document.getElementById("fotoTag").disabled = true;''')
ersetze('''    document.getElementById("bildWaehlen").disabled = false;''',
        '''    document.getElementById("bildWaehlen").disabled = false;
    document.getElementById("fotoTag").disabled = false;''')

# Foto-Kachel nur zeigen, wenn der gemeinsame Speicher läuft
ersetze('''    hinweis.hidden = geteilt;
    ablage.hidden = !geteilt;''', '''    hinweis.hidden = geteilt;
    ablage.hidden = !geteilt;
    var schnell = document.getElementById("fotoschnell");
    if(schnell) schnell.hidden = !geteilt;''')

# --------------------------------------------- Statusband ohne Google-Einrichtung
ersetze('    Einrichtung.anbieten(true);\n    return;', '    return;')
ersetze('  Einrichtung.anbieten(gewuenscht);\n}', '}')
ersetze('''      : "Das Podest, die Teamzahlen und die Bilder siehst du so nicht. Öffne die Seite über den Link, "
        + "den Joel geteilt hat.";''', '''      : "Das Podest, die Teamzahlen und die Bilder siehst du so nicht.";''')
ersetze('''    titel.textContent = "Der gemeinsame Stand läuft.";
    text.textContent = "Alle sehen Podest, Teamzahlen und Bilder live. Hier lässt sich die Adresse "
      + "ändern und der Link für das Team holen.";''', '''    titel.textContent = "Der gemeinsame Stand läuft.";
    text.textContent = "Alle sehen Podest, Teamzahlen und Bilder live.";''')

# Bilder auch dann laden, wenn man direkt im Register Tag hochlädt
ersetze('''  Team.starte();
  Bilder.starte();
})();''', '''  Team.starte();
  Bilder.starte();
  /* Stand vom Server neu holen, wenn jemand zur Seite zurückkehrt (Handy aus der Tasche) */
  document.addEventListener("visibilitychange", function(){
    if(document.hidden || Speicher.modus!=="api") return;
    Speicher.holeEigene().then(function(neu){
      if(neu){ baueTage(); baueKarten(); baueWochen(); aktualisiere(false); }
    });
  });
})();''')


# ------------------------------------------------ Mehrere Geräte gleichzeitig
# Merkt sich, wann dieses Gerät zuletzt mit dem Server abgeglichen hat.
ersetze('  var modus="lokal", daten={}, db=null, uid=null, kuerzel="", person="", zeit=0;',
        '  var modus="lokal", daten={}, db=null, uid=null, kuerzel="", person="", zeit=0, sync=0, kette=Promise.resolve();')
ersetze('person = roh.person || ""; zeit = +roh.zeit || 0;',
        'person = roh.person || ""; zeit = +roh.zeit || 0; sync = +roh.sync || 0;')
ersetze('JSON.stringify({tage:daten, kuerzel:kuerzel, person:person, zeit:zeit})); }',
        'JSON.stringify({tage:daten, kuerzel:kuerzel, person:person, zeit:zeit, sync:sync})); }')
ersetze('        daten = a.daten; zeit = +a.zeit||0; lokalSichern(); return true;',
        '        daten = a.daten; zeit = +a.zeit||0; sync = zeit; lokalSichern(); return true;')

# Speichern nacheinander statt gleichzeitig, und vor dem Senden Tage ergänzen,
# die ein anderes Gerät derselben Person inzwischen eingetragen hat.
ersetze("""  async function sichern(){
    zeit = Date.now();
    lokalSichern();
    if(modus==="api"){
      var k = kennung();
      if(!k) return;
      var b2 = bilanz();
      try{""", """  function sichern(){
    zeit = Date.now();
    lokalSichern();
    if(modus==="api"){
      kette = kette.then(apiSichern, apiSichern);
      return kette;
    }
    return dbSichern();
  }

  async function apiSichern(){
      var k = kennung();
      if(!k) return;
      var dazu = false;
      try{
        var s = await Netz.holen("action=mein&kennung="+encodeURIComponent(k));
        if(s && s.ok && s.daten && (+s.zeit||0) > sync){
          Object.keys(s.daten).forEach(function(t){
            if(t==="wochen"){
              var w = s.daten.wochen || {};
              daten.wochen = daten.wochen || {};
              Object.keys(w).forEach(function(i){
                if(!(i in daten.wochen)){ daten.wochen[i] = w[i]; dazu = true; }
              });
            } else if(!(t in daten)){ daten[t] = s.daten[t]; dazu = true; }
          });
        }
      }catch(e){}
      if(dazu){
        lokalSichern();
        try{ baueTage(); baueKarten(); baueWochen(); aktualisiere(false); }catch(e){}
      }
      var b2 = bilanz();
      var jetzt = Date.now();
      try{""")
ersetze("""          daten: daten, zeit: zeit});
        if(typeof Team!=="undefined" && Team.frisch) Team.frisch();
      }catch(e){}
      return;
    }
    if(modus!=="db" || !uid) return;""", """          daten: daten, zeit: jetzt});
        sync = jetzt; lokalSichern();
        if(typeof Team!=="undefined" && Team.frisch) Team.frisch();
      }catch(e){}
  }

  async function dbSichern(){
    if(modus!=="db" || !uid) return;""")

# Freier Name («Andere Person»): zuerst den Stand dieses Namens holen
ersetze("""  tippUhr = setTimeout(function(){
    Speicher.person = ""; Speicher.kuerzel = v;
    Speicher.sichern();""", """  tippUhr = setTimeout(function(){
    Speicher.person = ""; Speicher.kuerzel = v;
    Speicher.holeEigene().then(function(neu){
      if(neu){ baueTage(); baueKarten(); baueWochen(); aktualisiere(false); }
      Speicher.sichern();
    });""")
ersetze("""  Speicher.person = ""; Speicher.kuerzel = v;
  Speicher.sichern(); zeigeKuerzel();
});""", """  if(Speicher.kuerzel === v && !Speicher.person) { zeigeKuerzel(); return; }
  Speicher.person = ""; Speicher.kuerzel = v;
  Speicher.holeEigene().then(function(neu){
    if(neu){ baueTage(); baueKarten(); baueWochen(); aktualisiere(false); }
    Speicher.sichern(); zeigeKuerzel();
  });
});""")


# ------------------------------------------------ Alle Bilder als ZIP
ersetze('  <div class="galerie" id="galerie"></div>',
        '  <div class="galerie" id="galerie"></div>\n'
        '  <div class="zipzeile" id="zipZeile" hidden>\n'
        '    <button class="knopf zweit" id="zipLaden" type="button">Alle Bilder herunterladen (ZIP)</button>\n'
        '    <p class="uploadmeldung" id="zipStand" aria-live="polite"></p>\n'
        '  </div>')
ersetze('.exportzeile a{color:inherit}', '.exportzeile a{color:inherit}\n.zipzeile{margin:22px 0 0}')
ersetze('      galerie.innerHTML=""; box.hidden=true;',
        '      galerie.innerHTML=""; box.hidden=true; document.getElementById("zipZeile").hidden=true;')
ersetze('    leer.hidden=true; box.hidden=false;',
        '    leer.hidden=true; box.hidden=false; document.getElementById("zipZeile").hidden=false;')

ersetze("""    document.getElementById("collageBauen").addEventListener("click", collage);""",
        """    document.getElementById("zipLaden").addEventListener("click", alleAlsZip);
    document.getElementById("collageBauen").addEventListener("click", collage);""")

ersetze("""  function verdrahte(){""", r"""  /* ---- Alle Bilder als ZIP. Ohne Komprimierung (JPEG ist schon komprimiert),
     darum reicht ein kleiner eigener ZIP-Schreiber, keine fremde Bibliothek. */
  var CRC = (function(){ var t=[], c; for(var n=0;n<256;n++){ c=n;
    for(var k=0;k<8;k++) c = (c&1) ? (0xEDB88320^(c>>>1)) : (c>>>1); t[n]=c>>>0; } return t; })();
  function crc32(u){ var c=0xFFFFFFFF; for(var i=0;i<u.length;i++) c = CRC[(c^u[i])&0xFF]^(c>>>8); return (c^0xFFFFFFFF)>>>0; }
  function dosZeit(d){
    return { zeit: (d.getHours()<<11)|(d.getMinutes()<<5)|(Math.floor(d.getSeconds()/2)),
             datum: ((d.getFullYear()-1980)<<9)|((d.getMonth()+1)<<5)|d.getDate() };
  }
  function zipBauen(dateien){
    var teile=[], zentral=[], offset=0, enc=new TextEncoder();
    dateien.forEach(function(f){
      var name=enc.encode(f.name), crc=crc32(f.daten), n=f.daten.length, dz=dosZeit(f.wann||new Date());
      var h=new DataView(new ArrayBuffer(30));
      h.setUint32(0,0x04034b50,true); h.setUint16(4,20,true); h.setUint16(6,0x0800,true);
      h.setUint16(8,0,true); h.setUint16(10,dz.zeit,true); h.setUint16(12,dz.datum,true);
      h.setUint32(14,crc,true); h.setUint32(18,n,true); h.setUint32(22,n,true);
      h.setUint16(26,name.length,true); h.setUint16(28,0,true);
      teile.push(h.buffer, name, f.daten);
      var z=new DataView(new ArrayBuffer(46));
      z.setUint32(0,0x02014b50,true); z.setUint16(4,20,true); z.setUint16(6,20,true);
      z.setUint16(8,0x0800,true); z.setUint16(10,0,true); z.setUint16(12,dz.zeit,true); z.setUint16(14,dz.datum,true);
      z.setUint32(16,crc,true); z.setUint32(20,n,true); z.setUint32(24,n,true);
      z.setUint16(28,name.length,true); z.setUint32(42,offset,true);
      zentral.push(z.buffer, name);
      offset += 30 + name.length + n;
    });
    var groesse = zentral.reduce(function(s,x){ return s + x.byteLength; }, 0);
    var e=new DataView(new ArrayBuffer(22));
    e.setUint32(0,0x06054b50,true); e.setUint16(8,dateien.length,true); e.setUint16(10,dateien.length,true);
    e.setUint32(12,groesse,true); e.setUint32(16,offset,true);
    return new Blob(teile.concat(zentral,[e.buffer]), {type:"application/zip"});
  }
  function bytesAus(dataUrl){
    var b = atob(dataUrl.split(",")[1]||""), u = new Uint8Array(b.length);
    for(var i=0;i<b.length;i++) u[i]=b.charCodeAt(i);
    return u;
  }
  var zipLaeuft = false;
  async function alleAlsZip(){
    if(zipLaeuft || !eintraege.length) return;
    zipLaeuft = true;
    var knopf = document.getElementById("zipLaden"), stand = document.getElementById("zipStand");
    knopf.disabled = true; stand.style.color = "#5C5C5C";
    try{
      var liste = eintraege.slice();
      for(var i=0;i<liste.length;i++){
        if(liste[i].jpg) continue;
        stand.textContent = "Bild "+(i+1)+" von "+liste.length+" wird geladen.";
        if(Speicher.modus==="api"){
          var a = await Netz.holen("action=bild&id="+encodeURIComponent(liste[i].id));
          if(a && a.jpg) liste[i].jpg = a.jpg;
        }
      }
      stand.textContent = "ZIP wird gebaut.";
      var z2 = function(n){ return String(n).padStart(2,"0"); };
      var dateien = [], zeilen = [["Nr","Datei","Name","Datum","Beschreibung"]];
      liste.slice().sort(function(a,b){ return a.zeit-b.zeit; }).forEach(function(e, i){
        if(!/^data:image\/jpeg;base64,/.test(e.jpg||"")) return;
        var d = new Date(e.zeit);
        var datei = z2(i+1) + "_" + d.getFullYear()+"-"+z2(d.getMonth()+1)+"-"+z2(d.getDate())
          + "_" + z2(d.getHours())+z2(d.getMinutes()) + "_" + (slug(e.kuerzel)||"bild") + ".jpg";
        dateien.push({name: datei, daten: bytesAus(e.jpg), wann: d});
        zeilen.push([i+1, datei, e.kuerzel, d.toLocaleString("de-CH"), e.text||""]);
      });
      var csv = "﻿" + zeilen.map(function(z){
        return z.map(function(f){ var t=String(f==null?"":f); if(/^[=+\-@]/.test(t)) t="'"+t;
          return '"'+t.replace(/"/g,'""')+'"'; }).join(";");
      }).join("\r\n");
      dateien.push({name: "bilder-liste.csv", daten: new TextEncoder().encode(csv), wann: new Date()});
      var blob = zipBauen(dateien);
      var url = URL.createObjectURL(blob), a2 = document.createElement("a");
      a2.href = url; a2.download = "nachhaltigkeits-challenge-bilder.zip";
      document.body.appendChild(a2); a2.click(); a2.remove();
      setTimeout(function(){ URL.revokeObjectURL(url); }, 60000);
      stand.textContent = (dateien.length-1) + " Bilder heruntergeladen ("
        + (blob.size/1048576).toFixed(1).replace(".",",") + " MB).";
    }catch(err){
      stand.style.color = "#B00000";
      stand.textContent = "Das Herunterladen hat nicht geklappt. Bitte nochmals versuchen.";
    }
    knopf.disabled = false; zipLaeuft = false;
  }

  function verdrahte(){""")


# ------------------------------------- Grosse Vorschau und «Meine Fotos»
ersetze('        <p class="uploadmeldung" id="fotoTagMeldung" aria-live="polite"></p>\n',
        '        <p class="uploadmeldung" id="fotoTagMeldung" aria-live="polite"></p>\n'
        '        <div class="meinefotos" id="meineFotos" hidden>\n'
        '          <p class="mfkopf">Meine Fotos <span id="mfAnzahl"></span></p>\n'
        '          <div class="mfreihe" id="mfReihe"></div>\n'
        '        </div>\n')
ersetze('<div id="effekt" role="status" aria-live="polite" aria-hidden="true">',
        '<div class="leuchte" id="leuchte" hidden role="dialog" aria-modal="true" aria-label="Bild gross ansehen">\n'
        '  <div class="lkopf">\n'
        '    <div class="linfo"><b id="lName"></b><span id="lZeit"></span></div>\n'
        '    <button class="lzu" id="lZu" type="button" aria-label="Schliessen">&times;</button>\n'
        '  </div>\n'
        '  <div class="lbild">\n'
        '    <button class="lpfeil links" id="lZurueck" type="button" aria-label="Vorheriges Bild">&#8249;</button>\n'
        '    <img id="lImg" alt="">\n'
        '    <button class="lpfeil rechts" id="lWeiter" type="button" aria-label="Nächstes Bild">&#8250;</button>\n'
        '  </div>\n'
        '  <p class="ltext" id="lText"></p>\n'
        '  <div class="lknoepfe">\n'
        '    <button class="knopf zweit" id="lLaden" type="button">Herunterladen</button>\n'
        '    <button class="knopf lweg" id="lWeg" type="button">Löschen</button>\n'
        '  </div>\n'
        '  <p class="lzaehler" id="lZaehler"></p>\n'
        '</div>\n\n'
        '<div id="effekt" role="status" aria-live="polite" aria-hidden="true">')
ersetze('.zipzeile{margin:22px 0 0}', '.zipzeile{margin:22px 0 0}\n'
  '.bildkachel img{cursor:zoom-in}\n'
  '.meinefotos{margin:14px 0 0}\n'
  '.mfkopf{font-family:\'HND\',Arial,sans-serif;font-size:14px;margin:0 0 8px}\n'
  '.mfkopf span{color:#5C5C5C}\n'
  '.mfreihe{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}\n'
  '.mfbild{position:relative;border-radius:10px;overflow:hidden;background:var(--flaeche);aspect-ratio:1/1}\n'
  '.mfbild img{width:100%;height:100%;object-fit:cover;display:block;cursor:zoom-in}\n'
  '.mfbild .weg{position:absolute;right:4px;top:4px;width:26px;height:26px;border:0;border-radius:50%;'
  'background:rgba(0,0,0,.6);color:#fff;font-size:15px;line-height:26px;padding:0;cursor:pointer}\n'
  '.leuchte{position:fixed;inset:0;z-index:9000;background:#0C121A;color:#fff;display:flex;'
  'flex-direction:column;padding:max(14px,env(safe-area-inset-top)) 16px max(16px,env(safe-area-inset-bottom))}\n'
  '.leuchte[hidden]{display:none}\n'
  '.lkopf{display:flex;align-items:flex-start;justify-content:space-between;gap:12px}\n'
  '.linfo b{font-family:\'HND\',Arial,sans-serif;font-weight:normal;font-size:17px;display:block}\n'
  '.linfo span{font-size:13px;opacity:.75}\n'
  '.lzu{background:rgba(255,255,255,.14);border:0;color:#fff;width:44px;height:44px;border-radius:50%;'
  'font-size:26px;line-height:44px;padding:0;cursor:pointer;flex:none}\n'
  '.lbild{flex:1;min-height:0;display:flex;align-items:center;justify-content:center;position:relative;margin:12px 0}\n'
  '.lbild img{max-width:100%;max-height:100%;object-fit:contain;border-radius:10px;touch-action:pan-y}\n'
  '.lpfeil{position:absolute;top:50%;transform:translateY(-50%);background:rgba(255,255,255,.16);border:0;'
  'color:#fff;width:44px;height:44px;border-radius:50%;font-size:30px;line-height:40px;padding:0;cursor:pointer}\n'
  '.lpfeil.links{left:0}.lpfeil.rechts{right:0}\n'
  '.ltext{text-align:center;margin:0 0 12px;font-size:15px;min-height:1px}\n'
  '.lknoepfe{display:flex;gap:10px;justify-content:center;flex-wrap:wrap}\n'
  '.lknoepfe .knopf{min-width:150px}\n'
  '.knopf.lweg{background:#C62828;color:#fff}\n'
  '.lzaehler{text-align:center;font-size:12px;opacity:.6;margin:10px 0 0}')

# weg() meldet zurück, ob gelöscht wurde
ersetze("""  async function weg(id){
    if(!window.confirm("Dieses Bild löschen?")) return;
    try{
      if(Speicher.modus==="api"){
        var r = await Netz.senden({action:"bildWeg", id:id, kennung:Speicher.kennung()});
        if(!r || !r.ok) throw new Error("weg");
        await frischBilder();
      }
      else { await Speicher.db.doc("bilder/"+id).delete(); }
    }catch(e){ meldung("Löschen hat nicht geklappt.", true); }
  }""", """  async function weg(id){
    if(!window.confirm("Dieses Bild löschen? Das lässt sich nicht rückgängig machen.")) return false;
    try{
      if(Speicher.modus==="api"){
        var r = await Netz.senden({action:"bildWeg", id:id, kennung:Speicher.kennung()});
        if(!r || !r.ok) throw new Error("weg");
        eintraege = eintraege.filter(function(e){ return e.id!==id; });
        zeichne();
        await frischBilder();
      }
      else { await Speicher.db.doc("bilder/"+id).delete(); }
      meldung("Bild gelöscht.");
      return true;
    }catch(e){ meldung("Löschen hat nicht geklappt.", true); return false; }
  }""")

ersetze('      galerie.innerHTML=""; box.hidden=true; document.getElementById("zipZeile").hidden=true;',
        '      galerie.innerHTML=""; box.hidden=true; document.getElementById("zipZeile").hidden=true;\n'
        '      meineZeichnen(); leuchteAuffrischen();')
ersetze("""    galerie.innerHTML = html;
    Array.prototype.forEach.call(galerie.querySelectorAll(".weg"), function(b){
      b.addEventListener("click", function(){ weg(this.getAttribute("data-id")); });
    });
  }""", """    galerie.innerHTML = html;
    Array.prototype.forEach.call(galerie.querySelectorAll(".weg"), function(b){
      b.addEventListener("click", function(ev){ ev.stopPropagation(); weg(this.getAttribute("data-id")); });
    });
    Array.prototype.forEach.call(galerie.querySelectorAll(".bildkachel"), function(fig, i){
      var bild = fig.querySelector("img");
      if(bild && eintraege[i]){ var id = eintraege[i].id;
        bild.addEventListener("click", function(){ leuchteAuf(id); }); }
    });
    meineZeichnen(); leuchteAuffrischen();
  }""")

ersetze("""  function verdrahte(){""", r"""  /* ---- «Meine Fotos» im Register Tag */
  function istMeins(e){ var k = Speicher.uid || Speicher.kennung(); return !!k && e.uid === k; }
  var JPG_OK = /^data:image\/jpeg;base64,[A-Za-z0-9+\/=]+$/;
  function meineZeichnen(){
    var box = document.getElementById("meineFotos"), reihe = document.getElementById("mfReihe");
    if(!box || !reihe) return;
    var meine = eintraege.filter(istMeins);
    box.hidden = !meine.length;
    document.getElementById("mfAnzahl").textContent = meine.length ? "("+meine.length+")" : "";
    reihe.innerHTML = meine.map(function(e){
      return '<div class="mfbild">'
        + (JPG_OK.test(e.jpg||"") ? '<img src="'+e.jpg+'" alt="'+sicher(e.text||"Mein Foto")+'" data-id="'+e.id+'">'
                                   : '<div class="platzhalter" style="width:100%;height:100%"></div>')
        + '<button class="weg" type="button" data-id="'+e.id+'" title="Foto löschen" aria-label="Foto löschen">&times;</button></div>';
    }).join("");
    Array.prototype.forEach.call(reihe.querySelectorAll(".weg"), function(b){
      b.addEventListener("click", function(){ weg(this.getAttribute("data-id")); });
    });
    Array.prototype.forEach.call(reihe.querySelectorAll("img"), function(b){
      b.addEventListener("click", function(){ leuchteAuf(this.getAttribute("data-id")); });
    });
  }

  /* ---- Grosse Vorschau mit Löschen, Herunterladen, Blättern */
  var offenId = null;
  function el2(id){ return document.getElementById(id); }
  function leuchteAuf(id){
    offenId = id;
    el2("leuchte").hidden = false;
    document.documentElement.style.overflow = "hidden";
    leuchteAuffrischen();
    try{ el2("lZu").focus(); }catch(e){}
  }
  function leuchteZu(){
    offenId = null;
    el2("leuchte").hidden = true;
    document.documentElement.style.overflow = "";
  }
  function leuchteAuffrischen(){
    if(offenId===null) return;
    var i = -1;
    for(var k=0;k<eintraege.length;k++) if(eintraege[k].id===offenId) i=k;
    if(i<0){ leuchteZu(); return; }
    var e = eintraege[i], d = new Date(e.zeit);
    el2("lImg").src = JPG_OK.test(e.jpg||"") ? e.jpg : "";
    el2("lImg").alt = e.text || ("Bild von " + e.kuerzel);
    el2("lName").textContent = e.kuerzel;
    el2("lZeit").textContent = d.getDate()+"."+(d.getMonth()+1)+"., "+String(d.getHours()).padStart(2,"0")
      + ":" + String(d.getMinutes()).padStart(2,"0") + " Uhr";
    el2("lText").textContent = e.text || "";
    el2("lWeg").hidden = !istMeins(e);
    el2("lZurueck").hidden = el2("lWeiter").hidden = eintraege.length < 2;
    el2("lZaehler").textContent = (i+1) + " von " + eintraege.length;
  }
  function blaettern(schritt){
    if(offenId===null || eintraege.length<2) return;
    var i = 0;
    for(var k=0;k<eintraege.length;k++) if(eintraege[k].id===offenId) i=k;
    offenId = eintraege[(i+schritt+eintraege.length)%eintraege.length].id;
    leuchteAuffrischen();
  }
  function einzelnLaden(){
    var e = eintraege.filter(function(x){ return x.id===offenId; })[0];
    if(!e || !JPG_OK.test(e.jpg||"")) return;
    var d = new Date(e.zeit), z2 = function(n){ return String(n).padStart(2,"0"); };
    var blob = new Blob([bytesAus(e.jpg)], {type:"image/jpeg"});
    var url = URL.createObjectURL(blob), a = document.createElement("a");
    a.href = url; a.download = d.getFullYear()+"-"+z2(d.getMonth()+1)+"-"+z2(d.getDate())+"_"
      + z2(d.getHours())+z2(d.getMinutes())+"_"+(slug(e.kuerzel)||"bild")+".jpg";
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function(){ URL.revokeObjectURL(url); }, 60000);
  }
  function leuchteVerdrahten(){
    el2("lZu").addEventListener("click", leuchteZu);
    el2("lZurueck").addEventListener("click", function(){ blaettern(-1); });
    el2("lWeiter").addEventListener("click", function(){ blaettern(1); });
    el2("lLaden").addEventListener("click", einzelnLaden);
    el2("lWeg").addEventListener("click", async function(){
      var id = offenId; if(!id) return;
      var nachher = null;
      for(var k=0;k<eintraege.length;k++) if(eintraege[k].id===id && eintraege.length>1)
        nachher = eintraege[(k+1)%eintraege.length].id;
      if(await weg(id)){ if(nachher){ offenId = nachher; leuchteAuffrischen(); } else leuchteZu(); }
    });
    el2("leuchte").addEventListener("click", function(ev){
      if(ev.target === this || ev.target.classList.contains("lbild")) leuchteZu();
    });
    document.addEventListener("keydown", function(ev){
      if(offenId===null) return;
      if(ev.key==="Escape") leuchteZu();
      else if(ev.key==="ArrowLeft") blaettern(-1);
      else if(ev.key==="ArrowRight") blaettern(1);
    });
    var startX = null;
    el2("lImg").addEventListener("touchstart", function(ev){ startX = ev.touches[0].clientX; }, {passive:true});
    el2("lImg").addEventListener("touchend", function(ev){
      if(startX===null) return;
      var dx = ev.changedTouches[0].clientX - startX; startX = null;
      if(Math.abs(dx) > 50) blaettern(dx < 0 ? 1 : -1);
    });
  }

  function verdrahte(){""")

ersetze("""    document.getElementById("zipLaden").addEventListener("click", alleAlsZip);""",
        """    document.getElementById("zipLaden").addEventListener("click", alleAlsZip);
    leuchteVerdrahten();""")

# Bei Namenswechsel «Meine Fotos» sofort anpassen
ersetze("""  vorschau.innerHTML = name ? avatarHtml(Speicher.person, name) : "";
  standText();
}""", """  vorschau.innerHTML = name ? avatarHtml(Speicher.person, name) : "";
  standText();
  if(typeof Bilder !== "undefined" && Bilder && Bilder.zeichne) Bilder.zeichne();
}""")


# ------------------------------------- Jeder darf jedes Bild löschen
ersetze("""        + (e.uid===(Speicher.uid||Speicher.kennung()) ? '<button class="weg" type="button" data-id="'+e.id+'" title="Bild löschen" aria-label="Bild löschen">&times;</button>' : '')""",
        """        + '<button class="weg" type="button" data-id="'+e.id+'" title="Bild löschen" aria-label="Bild löschen">&times;</button>'""")
ersetze('    el2("lWeg").hidden = !istMeins(e);', '    el2("lWeg").hidden = false;')
ersetze('Dein eigenes Bild kannst du jederzeit selber entfernen.',
        'Ein Bild lässt sich jederzeit mit dem × oder in der grossen Ansicht wieder löschen.')
ersetze('    if(!window.confirm("Dieses Bild löschen? Das lässt sich nicht rückgängig machen.")) return false;',
        '    var wem = eintraege.filter(function(x){ return x.id===id; })[0];\n'
        '    var frage = (wem && !istMeins(wem)) ? "Dieses Bild von "+wem.kuerzel+" löschen?" : "Dieses Bild löschen?";\n'
        '    if(!window.confirm(frage+" Das lässt sich nicht rückgängig machen.")) return false;')

# ------------------------------------- LinkedIn-Beitrag aus den Teamzahlen
ersetze('  <p class="exportzeile">Für die Auswertung: <a href="/api?action=export" download>Stand als Tabelle (CSV) herunterladen</a></p>',
        '  <p class="exportzeile">Für die Auswertung: <a href="/api?action=export" download>Stand als Tabelle (CSV) herunterladen</a></p>\n'
        '  <details class="linkedin" id="linkedin">\n'
        '    <summary>LinkedIn-Beitrag erstellen</summary>\n'
        '    <p class="klein">Für die Kommunikation: ein Entwurf mit den aktuellen Zahlen des ganzen Teams, ohne Namen und ohne Rangliste. '
        'Text anpassen und kopieren. Collage und Fotos gibt es im Register «Bilder».</p>\n'
        '    <div class="lizahlen" id="liZahlen"></div>\n'
        '    <div class="listeuer">\n'
        '      <label>Tonalität <select id="liTon">'
        '<option value="persoenlich">Persönlich</option>'
        '<option value="sachlich">Sachlich mit Zahlen</option>'
        '<option value="kurz">Kurz</option></select></label>\n'
        '      <label class="lihaken"><input type="checkbox" id="liCo2" checked> CO₂-Schätzung erwähnen</label>\n'
        '    </div>\n'
        '    <textarea id="liText" rows="18" aria-label="Entwurf LinkedIn-Beitrag"></textarea>\n'
        '    <p class="liknoepfe"><button class="knopf" id="liKopie" type="button">Text kopieren</button>\n'
        '      <button class="knopf zweit" id="liNeu" type="button">Mit aktuellen Zahlen neu erzeugen</button></p>\n'
        '    <p class="uploadmeldung" id="liStand" aria-live="polite"></p>\n'
        '    <p class="klein lihinweis">Zur CO₂-Zahl: grobe, vorsichtige Schätzung. Verglichen wird mit dem Arbeitsweg allein im Auto '
        '(Schweizer Durchschnitt 14,5 km einfach) und einem Fleischmenü. Der öffentliche Verkehr ist mit dem Buswert gerechnet, '
        'Homeoffice ohne Ersparnis, Geschäftstermine mit der kürzesten Strecke (Baar). Faktoren: mobitool und ESU-services, siehe «Wissenswertes». '
        'Im Beitrag immer als «rund» und «geschätzt» stehen lassen.</p>\n'
        '  </details>')

ersetze('.zipzeile{margin:22px 0 0}', '.zipzeile{margin:22px 0 0}\n'
  '.linkedin{margin:22px 0 0;max-width:820px;border:1px solid var(--linie);border-radius:var(--r);padding:0 18px}\n'
  '.linkedin summary{font-family:\'HND\',Arial,sans-serif;font-size:17px;padding:16px 0;cursor:pointer}\n'
  '.linkedin[open]{padding-bottom:18px}\n'
  '.lizahlen{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px;margin:14px 0}\n'
  '.lizahlen div{background:var(--flaeche);border-radius:12px;padding:12px}\n'
  '.lizahlen b{font-family:\'HND\',Arial,sans-serif;font-weight:normal;font-size:22px;display:block}\n'
  '.lizahlen span{font-size:12px;color:#5C5C5C}\n'
  '.listeuer{display:flex;gap:16px;flex-wrap:wrap;align-items:center;margin:0 0 10px;font-size:14px}\n'
  '.listeuer select{font:inherit;font-size:16px;padding:6px 8px;border:1px solid var(--linie);border-radius:8px;margin-left:6px;background:#fff}\n'
  '.lihaken input{margin-right:6px}\n'
  '#liText{width:100%;box-sizing:border-box;font:inherit;font-size:15px;line-height:1.5;padding:12px;border:1px solid var(--linie);border-radius:10px;resize:vertical}\n'
  '.liknoepfe{display:flex;gap:10px;flex-wrap:wrap;margin:12px 0 0}\n'
  '.lihinweis{margin-top:10px;color:#5C5C5C}')

ersetze("function statusZeigen(){", r"""/* ======================================================= LinkedIn-Beitrag */
var LinkedIn = (function(){
  var z = null;
  function el(id){ return document.getElementById(id); }
  function zahl(n){ return Math.round(n).toLocaleString("de-CH"); }
  function rechne(z){
    var w = z.weg, pendel = w.velo + w.oev + w.mit + w.auto;
    /* kg CO2e weniger pro Tag gegenüber Auto allein (8,29 kg) bzw. Fleischmenü (3,6 kg) */
    var co2 = w.velo*8.13 + w.oev*4.66 + w.mit*4.15 + z.dienst.ohne*2.23 + z.essen.vegi*1.9;
    return {
      personen: z.personen, tage: z.tage,
      anteil: pendel ? Math.round((w.velo + w.oev) / pendel * 100) : 0,
      pendel: pendel, velo: w.velo, oev: w.oev, home: w.home,
      ohneAuto: z.dienst.ohne, vegi: z.essen.vegi, mehrweg: z.essen.mehrweg,
      treppe: z.sozial.treppe, zusammen: z.sozial.zusammen, zuger: z.woche.zuger,
      repariert: z.woche.repariert, bilder: z.bilder,
      schnitt: z.tage ? (z.oeko / z.tage) : 0,
      co2: Math.round(co2 / 10) * 10, km: Math.round(co2 / 0.2858 / 10) * 10
    };
  }
  function zeile(bed, text){ return bed ? text + "\n" : ""; }
  function mz(n, eins, viele){ return n + " " + (n === 1 ? eins : viele); }
  function entwurf(k, ton, mitCo2){
    var zr = ZEITRAUM_TEXT.replace(/ 2026$/, "");
    var co2 = mitCo2 && k.co2 >= 10;
    if(ton === "kurz"){
      return k.personen + " Mitarbeitende, " + k.tage + " Arbeitstage, eine gemeinsame Challenge 🌱\n\n"
        + (k.pendel ? k.anteil + " % unserer Arbeitswege mit Velo, zu Fuss oder ÖV" : "")
        + (k.pendel && k.vegi ? " und " : "") + (k.vegi ? mz(k.vegi, "fleischloses Mittagessen", "fleischlose Mittagessen") : "") + ".\n"
        + zeile(co2, "Zusammen geschätzt rund " + zahl(k.co2) + " kg CO₂e weniger.")
        + "\nDanke, Team Zug Tourismus! 💚\n\n#Nachhaltigkeit #ZugTourismus #Zug";
    }
    if(ton === "sachlich"){
      return "Interne Nachhaltigkeits-Challenge bei Zug Tourismus: die Bilanz nach zwei Wochen\n\n"
        + "Vom " + zr + " hat unser Team täglich erfasst, wie nachhaltig der Arbeitstag war: Arbeitsweg, "
        + "Geschäftstermine, Mittagessen und Bürogewohnheiten.\n\nDie Zahlen:\n"
        + "• " + k.personen + " Mitarbeitende an insgesamt " + k.tage + " Arbeitstagen\n"
        + zeile(k.pendel, "• " + k.anteil + " % der Arbeitswege mit Velo, zu Fuss oder öffentlichem Verkehr")
        + zeile(k.home, "• " + mz(k.home, "Tag", "Tage") + " im Homeoffice")
        + zeile(k.ohneAuto, "• " + mz(k.ohneAuto, "Geschäftstermin", "Geschäftstermine") + " ohne eigenes Auto erledigt")
        + zeile(k.vegi, "• " + mz(k.vegi, "fleischloses Mittagessen", "fleischlose Mittagessen") + (k.mehrweg ? ", " + k.mehrweg + " Mal ohne Einwegverpackung" : ""))
        + zeile(k.treppe, "• " + k.treppe + " Mal Treppe statt Lift")
        + "• Im Schnitt " + k.schnitt.toFixed(1).replace(".", ",") + " von 12 möglichen Punkten pro Tag (Tagesziel 8)\n"
        + zeile(co2, "• Geschätzt rund " + zahl(k.co2) + " kg CO₂e weniger als mit Auto und Fleischmenü, "
            + "so viel wie rund " + zahl(k.km) + " km allein im Auto")
        + "\nDie Punkte sind nach Wirkung gewichtet, gestützt auf Schweizer Emissionsfaktoren (mobitool, ESU-services). "
        + "Der Arbeitsweg ist der grösste Hebel und zählt deshalb am meisten.\n\n"
        + "Nachhaltigkeit beginnt im eigenen Betrieb. Wir bleiben dran.\n\n"
        + "#Nachhaltigkeit #ZugTourismus #Tourismus #Klimaschutz #Zug";
    }
    return k.personen + " Mitarbeitende, " + k.tage + " erfasste Arbeitstage, zwei Wochen: Unsere erste interne "
      + "Nachhaltigkeits-Challenge bei Zug Tourismus ist abgeschlossen. 🌱\n\n"
      + "Vom " + zr + " haben wir jeden Abend festgehalten, wie nachhaltig unser Arbeitstag war. Kein Wettbewerb, "
      + "sondern ein ehrlicher Blick auf die eigenen Gewohnheiten.\n\nDas ist dabei herausgekommen:\n"
      + zeile(k.pendel, "🚆 " + k.anteil + " % unserer Arbeitswege mit Velo, zu Fuss oder ÖV")
      + zeile(k.vegi, "🥗 " + mz(k.vegi, "fleischloses Mittagessen", "fleischlose Mittagessen"))
      + zeile(k.treppe, "🪜 " + k.treppe + " Mal Treppe statt Lift")
      + zeile(k.zusammen, "🤝 " + mz(k.zusammen, "gemeinsame Mittagspause", "gemeinsame Mittagspausen"))
      + zeile(k.zuger, "🛍️ " + k.zuger + " Mal bewusst bei Zuger Betrieben gegessen oder eingekauft")
      + zeile(k.bilder, "📸 " + mz(k.bilder, "Foto", "Fotos") + " aus unserem Arbeitsalltag")
      + (co2 ? "\nNach vorsichtiger Schätzung sind das rund " + zahl(k.co2) + " kg CO₂e weniger als mit Auto und "
          + "Fleischmenü. Das entspricht rund " + zahl(k.km) + " km allein im Auto.\n" : "")
      + "\nWas wir mitnehmen: Die grösste Wirkung hat der Arbeitsweg. Die kleinen Gewohnheiten im Büro zählen "
      + "trotzdem, weil sie sichtbar machen, worauf es ankommt.\n\n"
      + "Nachhaltigkeit ist für uns als Destination ein Kernthema. Wir wollen sie auch im eigenen Arbeitsalltag "
      + "leben. Danke ans ganze Team fürs Mitmachen! 💚\n\n"
      + "#Nachhaltigkeit #ZugTourismus #Teamkultur #Zug";
  }
  function kacheln(k){
    var t = [[k.personen, "Personen dabei"], [k.tage, "Arbeitstage erfasst"],
             [k.anteil + " %", "Arbeitswege Velo, zu Fuss, ÖV"], [k.vegi, "fleischlose Mittagessen"],
             [k.treppe, "Mal Treppe statt Lift"], [k.bilder, "Fotos"],
             ["≈ " + zahl(k.co2) + " kg", "CO₂e weniger (Schätzung)"]];
    el("liZahlen").innerHTML = t.map(function(x){
      return "<div><b>" + sicher(String(x[0])) + "</b><span>" + sicher(x[1]) + "</span></div>"; }).join("");
  }
  function erzeuge(){
    var stand = el("liStand");
    if(!z){ return; }
    if(!z.personen){
      el("liZahlen").innerHTML = "";
      el("liText").value = "";
      stand.style.color = "#5C5C5C";
      stand.textContent = "Noch keine Einträge. Der Entwurf entsteht, sobald das Team Tage erfasst hat.";
      return;
    }
    var k = rechne(z);
    kacheln(k);
    el("liText").value = entwurf(k, el("liTon").value, el("liCo2").checked);
    stand.style.color = "#5C5C5C";
    stand.textContent = "Stand der Zahlen: " + new Date().toLocaleString("de-CH", {dateStyle:"short", timeStyle:"short"}) + " Uhr";
  }
  async function laden(){
    var stand = el("liStand");
    if(Speicher.modus !== "api"){
      stand.style.color = "#B00000";
      stand.textContent = "Die Zahlen gibt es nur, wenn die Seite über den Team-Link geöffnet ist.";
      return;
    }
    stand.style.color = "#5C5C5C"; stand.textContent = "Zahlen werden geholt.";
    try{
      var a = await Netz.holen("action=kennzahlen");
      if(!a || !a.ok) throw new Error("kennzahlen");
      z = a.kennzahlen; erzeuge();
    }catch(e){
      stand.style.color = "#B00000";
      stand.textContent = "Die Zahlen liessen sich nicht laden. Bitte nochmals versuchen.";
    }
  }
  function kopieren(){
    var f = el("liText"), stand = el("liStand");
    var fertig = function(gut){
      stand.style.color = gut ? "#17A600" : "#B00000";
      stand.textContent = gut ? "Text kopiert. Jetzt in LinkedIn einfügen." : "Kopieren hat nicht geklappt, bitte von Hand markieren.";
    };
    if(navigator.clipboard && navigator.clipboard.writeText){
      navigator.clipboard.writeText(f.value).then(function(){ fertig(true); }, function(){
        try{ f.select(); fertig(document.execCommand("copy")); }catch(e){ fertig(false); } });
    } else { try{ f.select(); fertig(document.execCommand("copy")); }catch(e){ fertig(false); } }
  }
  el("linkedin").addEventListener("toggle", function(){ if(this.open) laden(); });
  el("liNeu").addEventListener("click", laden);
  el("liTon").addEventListener("change", erzeuge);
  el("liCo2").addEventListener("change", erzeuge);
  el("liKopie").addEventListener("click", kopieren);
  return {laden: laden, entwurf: entwurf, rechne: rechne};
})();

function statusZeigen(){""")


# ------------------------------------- Arbeitsweg: mehrere Verkehrsmittel
ersetze('{ id:"weg", name:"Arbeitsweg", farbe:"var(--blau)", typ:"auswahl", max:5, zaehler:"oeko",',
        '{ id:"weg", name:"Arbeitsweg", farbe:"var(--blau)", typ:"mehrfach", max:5, zaehler:"oeko",\n'
        '    hinweis:"Mehrere möglich, zum Beispiel ÖV und Auto. Gezählt wird der Durchschnitt, halbe Punkte aufgerundet.",')
ersetze("""  if(kat.typ==="auswahl") return w ? [w] : [];
  return Array.isArray(w) ? w : [];
}""", """  if(kat.typ==="auswahl") return w ? [w] : [];
  if(Array.isArray(w)) return w;
  return (typeof w === "string" && w) ? [w] : [];   /* ältere Einträge mit nur einem Wert */
}
/* Punkte einer Kategorie. «mehrfach»: Durchschnitt der gewählten Optionen,
   halbe Punkte aufgerundet, damit Kombinieren nie mehr gibt als das Beste allein. */
function katPunkte(eintrag, kat){
  var sel = gewaehlt(eintrag, kat);
  if(kat.typ==="schwelle") return (sel.length>=kat.schwelle) ? 1 : 0;
  var p = 0;
  for(var j=0;j<sel.length;j++)
    for(var k=0;k<kat.optionen.length;k++)
      if(kat.optionen[k].id===sel[j]) p += kat.optionen[k].wert;
  if(kat.typ==="mehrfach" && sel.length) p = Math.round(p / sel.length);
  return p;
}""")
ersetze("""    var sel=gewaehlt(eintrag,kat);
    if(kat.typ==="schwelle"){ if(sel.length>=kat.schwelle) p+=1; continue; }
    for(var j=0;j<sel.length;j++)
      for(var k=0;k<kat.optionen.length;k++)
        if(kat.optionen[k].id===sel[j]) p+=kat.optionen[k].wert;
  }
  return p;
}""", """    p += katPunkte(eintrag, kat);
  }
  return p;
}""")
ersetze("""    var sel=gewaehlt(e,kat), p=0;
    if(kat.typ==="schwelle"){ p = (sel.length>=kat.schwelle)?1:0; }
    else for(var j=0;j<sel.length;j++)
      for(var k=0;k<kat.optionen.length;k++)
        if(kat.optionen[k].id===sel[j]) p+=kat.optionen[k].wert;""", """    var p = katPunkte(e, kat);""")
ersetze('function istFertig(e){ return !!(e && e.weg && e.dienst); }',
        'function istFertig(e){ return !!(e && gewaehlt(e, KATEGORIEN[0]).length && e.dienst); }')
ersetze('      var wert = kat.typ==="auswahl" ? (o.wert>0?"+"+o.wert:"0") : (o.wert>0?"+"+o.wert:"");',
        '      var wert = (kat.typ==="auswahl"||kat.typ==="mehrfach") ? (o.wert>0?"+"+o.wert:"0") : (o.wert>0?"+"+o.wert:"");')
ersetze("""    var l = Array.isArray(e[kat.id]) ? e[kat.id] : [];
    e[kat.id] = (l.indexOf(opt.id)!==-1) ? l.filter(function(x){return x!==opt.id;}) : l.concat(opt.id);""",
        """    var l = gewaehlt(e, kat);
    e[kat.id] = (l.indexOf(opt.id)!==-1) ? l.filter(function(x){return x!==opt.id;}) : l.concat(opt.id);""")


# ============ Schutz vor fremdem Überschreiben, Sicherungen, Rückfrage (14.12.2026)
ersetze('  var modus="lokal", daten={}, db=null, uid=null, kuerzel="", person="", zeit=0, sync=0, kette=Promise.resolve();',
        '  var modus="lokal", daten={}, db=null, uid=null, kuerzel="", person="", zeit=0, sync=0, kette=Promise.resolve();\n'
        '  var besitzer="", konflikt=null;   /* besitzer: wem der lokale Stand gehört */')
ersetze('person = roh.person || ""; zeit = +roh.zeit || 0; sync = +roh.sync || 0;',
        'person = roh.person || ""; zeit = +roh.zeit || 0; sync = +roh.sync || 0;\n'
        '        besitzer = roh.besitzer || (hatEintraege(daten) ? kennung() : "");')
ersetze('JSON.stringify({tage:daten, kuerzel:kuerzel, person:person, zeit:zeit, sync:sync})); }',
        'JSON.stringify({tage:daten, kuerzel:kuerzel, person:person, zeit:zeit, sync:sync, besitzer:besitzer})); }')
ersetze('        if(probe && probe.ok){ modus="api"; await holeEigene(); return; }',
        '        if(probe && probe.ok){\n'
        '          modus="api";\n'
        '          if(hatEintraege(daten)) await sichereLokal("start", besitzer || kennung());\n'
        '          await holeEigene();\n'
        '          return;\n'
        '        }')

a = s.index("  /* Holt den eigenen Stand vom Server. Übernimmt ihn, wenn er neuer ist als der")
b = s.index("  /* Kennung ohne Konto: die gewählte Person, sonst der eingetippte Name.")
s = s[:a] + r"""  /* ---- Vergleich zweier Stände, Tag für Tag (interne Merker mit _ zählen nicht) */
  function leerEintrag(e){
    return !e || Object.keys(e).filter(function(k){ return k.charAt(0)!=="_"; }).every(function(k){
      var v = e[k]; return v==null || v==="" || (Array.isArray(v) && !v.length); });
  }
  function eintraegeVon(d){
    var m = {};
    Object.keys(d||{}).forEach(function(k){
      if(k==="wochen"){
        var w = d.wochen || {};
        Object.keys(w).forEach(function(i){
          if(Array.isArray(w[i]) && w[i].length) m["w:"+i] = JSON.stringify(w[i].slice().sort()); });
      } else if(!leerEintrag(d[k])){
        var o = {}; Object.keys(d[k]).sort().forEach(function(x){
          if(x.charAt(0)==="_") return;
          var v = d[k][x]; o[x] = Array.isArray(v) ? v.slice().sort() : v; });
        m[k] = JSON.stringify(o);
      }
    });
    return m;
  }
  function vergleich(lokal, server){
    var L = eintraegeVon(lokal), S = eintraegeVon(server);
    var lInS = Object.keys(L).every(function(k){ return S[k]===L[k]; });
    var sInL = Object.keys(S).every(function(k){ return L[k]===S[k]; });
    if(lInS && sInL) return "gleich";
    if(lInS) return "server-mehr";
    if(sInL) return "lokal-mehr";
    return "konflikt";
  }
  function zusammenfassung(d){
    var t=0, p=0;
    TAGE.forEach(function(x){ var e=(d||{})[x.key]; if(istErfasst(e)){ t++; p+=punkteVon(e); } });
    return {tage:t, punkte:p};
  }

  /* ---- Sicherungen: Kopie auf den Server, bevor ein Stand verworfen oder ersetzt wird */
  async function sichereStand(d, z, wem, grund){
    if(modus!=="api" || !hatEintraege(d)) return;
    var marke = (wem||"")+"|"+grund.split("-")[0]+"|"+JSON.stringify(d).length+"|"+z;
    try{ if(window.localStorage.getItem("zt-sicherung-marke")===marke) return; }catch(e){}
    try{
      var r = await Netz.senden({action:"sicherung", kennung: wem||"", person: person, kuerzel: kuerzel,
        daten: d, zeit: z, grund: grund, geraet: (navigator.userAgent||"").slice(0,40)});
      if(r && r.ok){ try{ window.localStorage.setItem("zt-sicherung-marke", marke); }catch(e){} }
    }catch(e){}
  }
  function sichereLokal(grund, wem){ return sichereStand(daten, zeit, wem, grund); }

  function neuZeichnen(){ try{ baueTage(); baueKarten(); baueWochen(); aktualisiere(false); }catch(e){} }

  /* Holt den eigenen Stand vom Server und gleicht ihn mit diesem Gerät ab.
     Ist einer der beiden vollständiger, gilt dieser. Weichen sie sonst ab,
     wird nachgefragt und bis dahin nichts gespeichert. Nichts wird verworfen,
     ohne vorher als Sicherung auf den Server zu gehen. */
  async function holeEigene(){
    if(modus!=="api") return false;
    var k = kennung(); if(!k) return false;
    var a;
    try{ a = await Netz.holen("action=mein&kennung="+encodeURIComponent(k)); }catch(e){ return false; }
    if(!a || !a.ok) return false;
    var server = (a.daten && hatEintraege(a.daten)) ? a.daten : null;
    var sZeit = +a.zeit || 0;
    if(!server) return false;
    if(a.wiederhergestellt && sZeit > zeit){      /* von Hand wiederhergestellt: gilt */
      if(hatEintraege(daten)) await sichereLokal("vor-wiederherstellung", besitzer || k);
      daten = server; zeit = sZeit; sync = sZeit; besitzer = k; konflikt = null; lokalSichern(); return true;
    }
    if(!hatEintraege(daten) || besitzer !== k){
      if(hatEintraege(daten)) await sichereLokal("vor-uebernahme", besitzer);
      daten = server; zeit = sZeit; sync = sZeit; besitzer = k; lokalSichern(); return true;
    }
    var v = vergleich(daten, server);
    if(v==="gleich"){ sync = Math.max(sync, sZeit); lokalSichern(); return false; }
    if(v==="server-mehr"){
      await sichereLokal("vor-uebernahme", k);
      daten = server; zeit = sZeit; sync = sZeit; lokalSichern(); return true;
    }
    if(v==="lokal-mehr"){ sync = Math.max(sync, sZeit); lokalSichern(); sichern(); return false; }
    await sichereLokal("konflikt-geraet", k);
    await sichereStand(server, sZeit, k, "konflikt-server");
    konflikt = {server: server, serverZeit: sZeit};
    zeigeKonflikt();
    return false;
  }

  /* Wechsel der Person auf diesem Gerät. Der lokale Stand gehört der bisherigen
     Person und wird nie unter dem neuen Namen gespeichert. */
  async function wechsle(neuPerson, neuKuerzel){
    var alt = besitzer;
    person = neuPerson || ""; kuerzel = neuKuerzel || "";
    var k = kennung();
    konflikt = null; versteckeKonflikt();
    if(!k){ lokalSichern(); return false; }
    var geleert = false;
    if(hatEintraege(daten) && alt && alt !== k){
      await sichereLokal("personenwechsel", alt);
      daten = {}; zeit = 0; sync = 0; geleert = true;
    }
    besitzer = k;
    lokalSichern();
    var neu = await holeEigene();
    return neu || geleert;
  }

  /* ---- Rückfrage bei zwei verschiedenen Ständen */
  function datumKurz(z){
    if(!z) return "unbekannt";
    var d = new Date(z);
    return d.getDate()+"."+(d.getMonth()+1)+"., "+String(d.getHours()).padStart(2,"0")+":"+String(d.getMinutes()).padStart(2,"0")+" Uhr";
  }
  function zeigeKonflikt(){
    var box = document.getElementById("konflikt"); if(!box || !konflikt) return;
    var g = zusammenfassung(daten), sv = zusammenfassung(konflikt.server);
    var p = personVon(person), name = p ? p.name : (kuerzel || "dich");
    document.getElementById("konfliktText").textContent =
      "Für «"+name+"» ist auf diesem Gerät ein anderer Stand gespeichert als im gemeinsamen Speicher. "
      + "Bitte wähle den Stand, der wirklich deiner ist. Der andere bleibt als Sicherung erhalten.";
    document.getElementById("konfliktGeraet").textContent =
      "Stand dieses Geräts: "+g.tage+(g.tage===1?" Tag, ":" Tage, ")+g.punkte+" Punkte (zuletzt "+datumKurz(zeit)+")";
    document.getElementById("konfliktServer").textContent =
      "Gemeinsamer Stand: "+sv.tage+(sv.tage===1?" Tag, ":" Tage, ")+sv.punkte+" Punkte (zuletzt "+datumKurz(konflikt.serverZeit)+")";
    box.hidden = false;
    try{ box.scrollIntoView({block:"start"}); }catch(e){}
  }
  function versteckeKonflikt(){ var box = document.getElementById("konflikt"); if(box) box.hidden = true; }
  function loese(wahl){
    if(!konflikt) return;
    var k = konflikt; konflikt = null; versteckeKonflikt();
    if(wahl==="server"){
      daten = k.server; zeit = k.serverZeit; sync = k.serverZeit; lokalSichern(); neuZeichnen();
      if(typeof zeigGespeichert==="function") zeigGespeichert();
      return;
    }
    /* Gerätestand gilt: nichts vom Server dazumischen */
    sync = Math.max(sync, k.serverZeit);
    sichern(); neuZeichnen();
    if(typeof zeigGespeichert==="function") zeigGespeichert();
  }
  (function(){
    var g = document.getElementById("konfliktGeraet"), sv = document.getElementById("konfliktServer");
    if(g) g.addEventListener("click", function(){ loese("geraet"); });
    if(sv) sv.addEventListener("click", function(){ loese("server"); });
  })();

""" + s[b:]

ersetze("""  async function apiSichern(){
      var k = kennung();
      if(!k) return;""", """  async function apiSichern(){
      if(konflikt) return;                       /* erst nach der Rückfrage */
      var k = kennung();
      if(!k) return;
      if(besitzer && besitzer !== k) return;     /* nie fremden Stand unter diesem Namen */""")
ersetze("""        sync = jetzt; lokalSichern();
        if(typeof Team!=="undefined" && Team.frisch) Team.frisch();""",
        """        sync = jetzt; besitzer = k; lokalSichern();
        if(typeof Team!=="undefined" && Team.frisch) Team.frisch();""")
ersetze("    start:start, sichern:sichern, holeEigene:holeEigene,",
        "    start:start, sichern:sichern, holeEigene:holeEigene, wechsle:wechsle,\n"
        "    get konflikt(){ return !!konflikt; },")

# Bedienelemente: Personenwechsel und freier Name nur noch über wechsle()
a = s.index('document.getElementById("personWahl").addEventListener("change",function(){')
b = s.index('document.getElementById("wieder").addEventListener("click"')
s = s[:a] + r"""function nachWechsel(neu){
  if(neu){ baueTage(); baueKarten(); baueWochen(); aktualisiere(false); }
  zeigeKuerzel();
  if(Speicher.kennung() && !Speicher.konflikt){ Speicher.sichern(); zeigGespeichert(); }
}
document.getElementById("personWahl").addEventListener("change",function(){
  var v = this.value, feld = document.getElementById("kuerzelFeld");
  feld.hidden = (v!=="andere");
  if(v==="andere"){ feld.hidden=false; feld.value=""; feld.focus(); return; }
  var p = personVon(v);
  Speicher.wechsle(v || "", (v && p) ? p.name : "").then(nachWechsel);
});
/* Freier Name: erst übernehmen, wenn fertig getippt (Feld verlassen oder Enter) */
document.getElementById("kuerzelFeld").addEventListener("input",function(){
  var v = this.value.trim().slice(0,24);
  var p2 = document.getElementById("avaVorschau");
  if(p2) p2.innerHTML = v ? avatarHtml("", v) : "";
});
function freiUebernehmen(){
  var v = document.getElementById("kuerzelFeld").value.trim().slice(0,24);
  if(!v || (Speicher.kuerzel === v && !Speicher.person)){ zeigeKuerzel(); return; }
  Speicher.wechsle("", v).then(nachWechsel);
}
document.getElementById("kuerzelFeld").addEventListener("blur", freiUebernehmen);
document.getElementById("kuerzelFeld").addEventListener("keydown", function(ev){
  if(ev.key==="Enter"){ ev.preventDefault(); this.blur(); }
});
""" + s[b:]

# Markup und Gestaltung der Rückfrage
ersetze('<div class="statusband" id="statusband" hidden>',
        '<div class="konflikt" id="konflikt" hidden role="alertdialog" aria-labelledby="konfliktTitel">\n'
        '  <b id="konfliktTitel">Zwei verschiedene Stände gefunden</b>\n'
        '  <p id="konfliktText"></p>\n'
        '  <div class="kwahl">\n'
        '    <button class="knopf" id="konfliktGeraet" type="button"></button>\n'
        '    <button class="knopf zweit" id="konfliktServer" type="button"></button>\n'
        '  </div>\n'
        '</div>\n'
        '<div class="statusband" id="statusband" hidden>')
ersetze('.zipzeile{margin:22px 0 0}', '.zipzeile{margin:22px 0 0}\n'
  '.konflikt{margin:16px 0 0;border:2px solid #C62828;border-radius:var(--r);padding:16px 18px;background:#FFF5F5}\n'
  '.konflikt b{font-family:\'HND\',Arial,sans-serif;font-weight:normal;font-size:17px;display:block;margin:0 0 6px}\n'
  '.konflikt p{margin:0 0 12px;font-size:14px}\n'
  '.kwahl{display:flex;flex-direction:column;gap:10px;max-width:560px}\n'
  '.kwahl .knopf{text-align:left;white-space:normal}')

ziel.write_text(s, encoding="utf-8")
print("geschrieben:", ziel, len(s), "Zeichen")
