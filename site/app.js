// Falschparker-Atlas Köln: Karte mit Stadtteilen und Straßen. Daten aus data/, erzeugt von `falschparker report`.
"use strict";

const ARTEN = {
  alle: { label: "Verwarnungen insgesamt", wert: (w) => w[0] },
  fokus: { label: "Verwarnungen auf Geh- und Radwegen", wert: (w) => w[1] + w[2] + w[3] },
  gehweg: { label: "Verwarnungen auf Gehwegen", wert: (w) => w[1] },
  radweg: { label: "Verwarnungen auf Radwegen und gemeinsamen Geh- und Radwegen", wert: (w) => w[2] + w[3] },
};
const fmt = new Intl.NumberFormat("de-DE");
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const BASE = [0x2a, 0x30, 0x38], ROT = [0xe2, 0x00, 0x1a];
const ramp = (t) => {
  t = Math.max(0, Math.min(1, t));
  return "rgb(" + BASE.map((b, i) => Math.round(b + (ROT[i] - b) * t)).join(",") + ")";
};

const state = { art: "alle", jahr: null, ansicht: "karte" };
let meta, teile, strassen, map, teileLayer, strassenLayer, markers = [];

function readHash() {
  const p = new URLSearchParams(location.hash.slice(1));
  if (ARTEN[p.get("art")]) state.art = p.get("art");
  if (p.get("ansicht") === "satellit") state.ansicht = "satellit";
  const j = +p.get("jahr");
  if (meta.jahre.includes(j)) state.jahr = j;
}
function writeHash() {
  history.replaceState(null, "", "#jahr=" + state.jahr + "&art=" + state.art + (state.ansicht === "satellit" ? "&ansicht=satellit" : ""));
}
const yi = () => meta.jahre.indexOf(state.jahr);

function sparkline(werte, aktiv) {
  const w = 220, h = 50, max = Math.max(...werte, 1), bw = w / werte.length;
  const bars = werte.map((v, i) => {
    const bh = Math.max(1, (h - 12) * v / max);
    return `<rect x="${i * bw + 1}" y="${h - 12 - bh}" width="${bw - 2}" height="${bh}" rx="1.5" fill="${i === aktiv ? "#E2001A" : "#4A525C"}"><title>${meta.jahre[i]}: ${fmt.format(v)}</title></rect>`;
  }).join("");
  return `<svg width="${w}" height="${h}" role="img" aria-label="Verlauf je Jahr">${bars}
    <text x="0" y="${h}" font-size="9" fill="#6E7681">${meta.jahre[0]}</text>
    <text x="${w}" y="${h}" font-size="9" fill="#6E7681" text-anchor="end">${meta.jahre.at(-1)}</text></svg>`;
}

function popupStrasse(s) {
  const f = ARTEN[state.art].wert, werte = s.w.map(f);
  return `<div class="pop"><h3>${esc(s.n)}</h3><div class="meta">${esc(s.b || "Köln")}</div>
    <div class="val"><b>${fmt.format(werte[yi()])}</b> ${esc(ARTEN[state.art].label)} ${state.jahr}</div>
    ${sparkline(werte, yi())}</div>`;
}

function render() {
  const f = ARTEN[state.art].wert, i = yi();
  document.getElementById("jahr-label").textContent = state.jahr;
  document.getElementById("jahr").value = state.jahr;
  document.querySelectorAll("#arten button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.art === state.art));
  document.querySelectorAll(".basemap button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.ansicht === state.ansicht));

  const summen = meta.summe.map(f);
  document.getElementById("summe").textContent = fmt.format(summen[i]);
  document.getElementById("summe-label").textContent = ARTEN[state.art].label + " " + state.jahr;
  const d = document.getElementById("delta");
  if (i > 0 && summen[i - 1]) {
    const c = (summen[i] - summen[i - 1]) / summen[i - 1];
    d.textContent = (c >= 0 ? "+" : "−") + fmt.format(Math.round(Math.abs(c) * 100)) + " % gegenüber " + meta.jahre[i - 1];
  } else d.textContent = "";
  const yrs = document.getElementById("years"), max = Math.max(...summen, 1);
  yrs.replaceChildren(...summen.map((v, k) => {
    const b = document.createElement("button");
    b.style.height = Math.max(2, 70 * v / max) + "%";
    b.className = k === i ? "on" : "";
    b.title = meta.jahre[k] + ": " + fmt.format(v);
    b.setAttribute("aria-label", b.title);
    const s = document.createElement("span");
    s.textContent = "'" + String(meta.jahre[k]).slice(2);
    b.append(s);
    b.onclick = () => { state.jahr = meta.jahre[k]; update(); };
    return b;
  }));

  // Stadtteile: Wurzelskala, damit die Innenstadt nicht alles überstrahlt.
  const tmax = Math.max(...teile.features.map((t) => f(t.properties.w[i])), 1);
  teileLayer.eachLayer((l) => {
    const v = f(l.feature.properties.w[i]);
    l.setStyle({ fillColor: v ? ramp(Math.sqrt(v / tmax)) : "#2A3038", fillOpacity: state.ansicht === "satellit" ? 0.35 : 0.62, color: "#4A525C", weight: 0.8 });
    l.setTooltipContent(`<b>${esc(l.feature.properties.name)}</b><br>${fmt.format(v)} ${esc(ARTEN[state.art].label)} ${state.jahr}`);
  });

  // Straßen: Kreisfläche proportional zur Anzahl.
  const smax = Math.max(...strassen.map((s) => f(s.w[i])), 1);
  markers.forEach(({ m, s }) => {
    const v = f(s.w[i]);
    m.setRadius(v ? 1.5 + 15 * Math.sqrt(v / smax) : 0);
    m.setStyle({ opacity: v ? 1 : 0, fillOpacity: v ? 0.75 : 0 });
    if (m.isPopupOpen()) m.setPopupContent(popupStrasse(s));
  });

  const top = strassen.map((s) => [s, f(s.w[i])]).filter((x) => x[1] > 0).sort((a, b) => b[1] - a[1]).slice(0, 10);
  document.getElementById("top").replaceChildren(...top.map(([s, v]) => {
    const li = document.createElement("li");
    li.tabIndex = 0;
    li.innerHTML = `<span class="name">${esc(s.n)}<br><span class="bez">${esc(s.b || "")}</span></span><span class="n">${fmt.format(v)}</span>`;
    const open = () => {
      const mk = markers.find((x) => x.s === s).m;
      map.flyTo(mk.getLatLng(), 15, { duration: 0.6 });
      mk.openPopup();
    };
    li.onclick = open;
    li.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(); } };
    return li;
  }));
  writeHash();
}
const update = render;

async function main() {
  [meta, teile] = await Promise.all(["data/strassen.json", "data/stadtteile.geojson"].map((u) => fetch(u).then((r) => r.json())));
  strassen = meta.strassen;
  state.jahr = meta.jahre.at(-1);
  readHash();
  document.getElementById("stand").textContent = meta.stand;
  const r = document.getElementById("jahr");
  r.min = meta.jahre[0]; r.max = meta.jahre.at(-1); r.step = 1;
  r.oninput = () => { state.jahr = +r.value; update(); };
  document.querySelectorAll("#arten button").forEach((b) => (b.onclick = () => { state.art = b.dataset.art; update(); }));

  map = L.map("map", { zoomControl: true, preferCanvas: true }).setView([50.94, 6.96], 11);
  map.attributionControl.setPrefix('<a href="https://leafletjs.com">Leaflet</a>');
  // Karte: OpenStreetMap-Kacheln, per CSS abgedunkelt (siehe .tiles in style.css).
  // Satellit: Digitale Orthophotos von Geobasis NRW (WMS, Datenlizenz Deutschland – Zero).
  const ansichten = {
    karte: L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19, className: "tiles",
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>-Mitwirkende · Daten: Stadt Köln',
    }),
    satellit: L.tileLayer.wms("https://www.wms.nrw.de/geobasis/wms_nw_dop", {
      layers: "nw_dop_rgb", format: "image/jpeg", version: "1.3.0", maxZoom: 19,
      attribution: 'Luftbild &copy; <a href="https://www.bezreg-koeln.nrw.de/geobasis-nrw">Geobasis NRW</a> · Daten: Stadt Köln',
    }),
  };
  ansichten[state.ansicht].addTo(map);
  const umschalter = L.control({ position: "topright" });
  umschalter.onAdd = () => {
    const d = L.DomUtil.create("div", "seg basemap");
    d.setAttribute("role", "group");
    d.setAttribute("aria-label", "Kartenansicht");
    for (const [key, label] of [["karte", "Karte"], ["satellit", "Satellit"]]) {
      const b = L.DomUtil.create("button", "", d);
      b.textContent = label;
      b.dataset.ansicht = key;
      b.onclick = () => {
        if (state.ansicht === key) return;
        map.removeLayer(ansichten[state.ansicht]);
        state.ansicht = key;
        ansichten[key].addTo(map).bringToBack();
        update();
      };
    }
    L.DomEvent.disableClickPropagation(d);
    return d;
  };
  umschalter.addTo(map);
  teileLayer = L.geoJSON(teile, {
    onEachFeature: (feat, l) => {
      l.bindTooltip("", { sticky: true });
      l.on("mouseover", () => l.setStyle({ weight: 2.2, color: "#FFFFFF" }));
      l.on("mouseout", () => l.setStyle({ weight: 0.8, color: "#4A525C" }));
    },
  }).addTo(map);
  map.fitBounds(teileLayer.getBounds(), { padding: [10, 10] });
  strassenLayer = L.layerGroup().addTo(map);
  markers = strassen.map((s) => {
    const m = L.circleMarker([s.c[1], s.c[0]], { color: "#161B22", weight: 1, fillColor: "#E2001A" });
    m.bindPopup(() => popupStrasse(s));
    m.addTo(strassenLayer);
    return { m, s };
  });
  document.getElementById("show-teile").onchange = (e) => e.target.checked ? teileLayer.addTo(map) : teileLayer.remove();
  document.getElementById("show-strassen").onchange = (e) => e.target.checked ? strassenLayer.addTo(map) : strassenLayer.remove();

  const legend = L.control({ position: "bottomleft" });
  legend.onAdd = () => {
    const d = L.DomUtil.create("div", "legend");
    d.innerHTML = "Stadtteile<div class='ramp'>" + [0, .2, .4, .6, .8, 1].map((t) => `<i style="background:${ramp(t)}"></i>`).join("") + "</div>wenige → viele";
    return d;
  };
  legend.addTo(map);
  render();
}
main().catch((e) => {
  document.getElementById("summe").textContent = "Daten konnten nicht geladen werden.";
  console.error(e);
});
