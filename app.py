import os

from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

DIGIT = {
    "black": 0, "brown": 1, "red": 2, "orange": 3, "yellow": 4,
    "green": 5, "blue": 6, "violet": 7, "gray": 8, "white": 9,
}

MULTIPLIER = {
    "black": 1, "brown": 10, "red": 100, "orange": 1_000,
    "yellow": 10_000, "green": 100_000, "blue": 1_000_000,
    "violet": 10_000_000, "gray": 100_000_000,
    "white": 1_000_000_000, "gold": 0.1, "silver": 0.01,
}

TOLERANCE = {
    "brown": 1, "red": 2, "green": 0.5, "blue": 0.25,
    "violet": 0.1, "gray": 0.05, "gold": 5, "silver": 10,
    "none": 20,
}

TEMP_COEFFICIENT = {
    "black": 250, "brown": 100, "red": 50, "orange": 15,
    "yellow": 25, "green": 20, "blue": 10, "violet": 5, "gray": 1,
}

PAGE = r"""
<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Kalkulator Resistor</title>
  <style>
    :root {
      font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
      color: #172033;
      background: #f2f5fa;
    }
    * { box-sizing: border-box; }
    body { margin: 0; padding: 20px; }
    main {
      max-width: 780px;
      margin: 20px auto;
      padding: 24px;
      background: white;
      border-radius: 18px;
      box-shadow: 0 8px 30px #18284618;
    }
    h1 { margin: 0 0 8px; font-size: 1.8rem; }
    h2 { margin: 0 0 12px; font-size: 1.25rem; }
    h3 { margin: 18px 0 8px; font-size: 1.05rem; }
    .intro, .help { color: #586174; }
    label { display: block; font-weight: 650; margin: 20px 0 8px; }
    select {
      width: 100%;
      padding: 12px;
      border: 1px solid #cbd3df;
      border-radius: 10px;
      font: inherit;
      background: white;
    }
    .help { font-size: .95rem; }
    .resistor-wrap {
      margin: 15px 0;
      padding: 8px;
      overflow-x: auto;
      background: #f8f9fc;
      border-radius: 12px;
    }
    svg { display: block; width: 100%; min-width: 360px; height: auto; }
    .palette {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(112px, 1fr));
      gap: 8px;
      margin-top: 12px;
    }
    .color-button {
      display: flex;
      align-items: center;
      gap: 8px;
      min-height: 44px;
      padding: 7px 9px;
      border: 1px solid #d5dbe5;
      border-radius: 9px;
      background: white;
      text-align: left;
      font: inherit;
      cursor: pointer;
    }
    .color-button:hover { border-color: #5478d4; background: #f7f9ff; }
    .swatch {
      width: 22px;
      height: 22px;
      flex: 0 0 22px;
      border: 1px solid #65708466;
      border-radius: 5px;
    }
    .result, .info-box {
      margin-top: 22px;
      padding: 17px;
      border-radius: 12px;
      background: #eef5ff;
      border-left: 5px solid #3971d6;
    }
    .result p, .info-box p { margin: 6px 0; }
    .error { color: #a32020; }
    .table-wrap { overflow-x: auto; }
    table {
      width: 100%;
      border-collapse: collapse;
      margin-top: 10px;
      font-size: .92rem;
    }
    th, td {
      padding: 9px 8px;
      border: 1px solid #dce2eb;
      text-align: left;
      white-space: nowrap;
    }
    th { background: #f2f5fa; }
    .color-name { display: flex; align-items: center; gap: 8px; }
    .table-swatch {
      width: 16px;
      height: 16px;
      display: inline-block;
      border: 1px solid #65708466;
      border-radius: 4px;
    }
    footer { color: #687184; font-size: .85rem; margin-top: 20px; }
    @media (max-width: 500px) {
      body { padding: 10px; }
      main { margin: 5px auto; padding: 18px; }
    }
  </style>
</head>
<body>
<main>
  <h1>Kalkulator Resistor</h1>
  <p class="intro">
    Pilih tipe resistor, kemudian klik pita pada gambar untuk memilih warnanya.
  </p>

  <label for="type">Tipe resistor</label>
  <select id="type">
    <option value="4">4 pita — 2 angka, pengali, toleransi</option>
    <option value="5">5 pita — 3 angka, pengali, toleransi</option>
    <option value="6">6 pita — 3 angka, pengali, toleransi, koefisien suhu</option>
  </select>

  <p class="help" id="instruction">
    Baca dari kiri ke kanan. Pita toleransi diberi jarak lebih jauh dari kelompok pita angka.
    Klik pita untuk memilih warnanya.
  </p>

  <div class="resistor-wrap">
    <svg id="resistor" viewBox="0 0 400 220" role="img"
         aria-label="Gambar resistor dengan pita warna yang dapat dipilih"></svg>
  </div>

  <strong id="palette-title">Pilih pita pada gambar</strong>
  <div class="palette" id="palette"></div>

  <section class="result" aria-live="polite">
    <h2>Hasil perhitungan</h2>
    <div id="result-content">Memuat hasil...</div>
  </section>

  <section class="info-box">
  <h2>Rumus mencari perhitungan nilai resistor</h2>

  <p><strong>Nilai = Angka Pita × Pengali*</strong></p>

  <ul>
    <li>4 pita: Angka = 2 pita depan</li>
    <li>5 / 6 pita: Angka = 3 pita depan</li>
    <li>Pita setelah angka: pengalinya</li>
  </ul>

  <h3>Toleransi</h3>
  <p><strong>Bawah = Nilai × (1 − toleransi/100)</strong></p>
  <p><strong>Atas = Nilai × (1 + toleransi/100)</strong></p>

  <h3>Contoh</h3>
  <p>Coklat - Hitam - Merah - Emas</p>

  <ul>
    <li>Angka: Coklat (1) + Hitam (0) = 10</li>
    <li>Pengali: Merah = × 100</li>
    <li>Jadi: 10 × 100 = 1.000 Ohm / 1 kOhm</li>
    <li>Toleransi Emas = ±5%</li>
  </ul>

  <p><strong>Batasnya: 950 - 1.050 Ohm</strong></p>
</section>

  <section class="info-box">
    <h2>Tabel kode warna resistor</h2>
    <p>
      Nilai kolom pengali adalah faktor pengali. Contoh: faktor 1 k berarti dikalikan 1.000.
      Tanda “—” berarti warna tersebut tidak digunakan untuk fungsi itu.
    </p>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Warna</th>
            <th>Angka</th>
            <th>Pengali</th>
            <th>Toleransi</th>
            <th>Koefisien suhu (ppm/°C)</th>
          </tr>
        </thead>
        <tbody id="color-table"></tbody>
      </table>
    </div>
  </section>

  <footer>
    Pita keenam menunjukkan koefisien suhu dalam ppm/°C. Contohnya, 100 ppm/°C
    berarti perubahan resistansi sekitar 100 bagian per sejuta untuk setiap perubahan suhu 1°C.
  </footer>
</main>

<script>
const colorInfo = {
  black:  {name: "Hitam",       hex: "#202124"},
  brown:  {name: "Cokelat",     hex: "#8b4b28"},
  red:    {name: "Merah",       hex: "#e53935"},
  orange: {name: "Oranye",      hex: "#fb8c00"},
  yellow: {name: "Kuning",      hex: "#fdd835"},
  green:  {name: "Hijau",       hex: "#43a047"},
  blue:   {name: "Biru",        hex: "#1e88e5"},
  violet: {name: "Ungu",        hex: "#8e24aa"},
  gray:   {name: "Abu-abu",     hex: "#8d9299"},
  white:  {name: "Putih",       hex: "#ffffff"},
  gold:   {name: "Emas",        hex: "#c5a028"},
  silver: {name: "Perak",       hex: "#b8bec7"},
  none:   {name: "Tanpa pita",  hex: "#d6a65f"}
};

const roleNames = {
  digit: "Angka",
  multiplier: "Pengali",
  tolerance: "Toleransi",
  tempco: "Koef. suhu"
 };
 
 const multiplierValues = {
  black: 1,
  brown: 10,
  red: 100,
  orange: 1000,
  yellow: 10000,
  green: 100000,
  blue: 1000000,
  violet: 10000000,
  gray: 100000000,
  white: 1000000000,
  gold: 0.1,
  silver: 0.01
};

const toleranceValues = {
  brown: 1,
  red: 2,
  green: 0.5,
  blue: 0.25,
  violet: 0.1,
  gray: 0.05,
  gold: 5,
  silver: 10,
  none: 20
};

const digitValues = {
  black: 0, brown: 1, red: 2, orange: 3, yellow: 4,
  green: 5, blue: 6, violet: 7, gray: 8, white: 9
};

const multiplierLabels = {
  black: "×1", brown: "×10", red: "×100", orange: "×1 k",
  yellow: "×10 k", green: "×100 k", blue: "×1 M",
  violet: "×10 M", gray: "×100 M", white: "×1 G",
  gold: "×0,1", silver: "×0,01"
};

const toleranceLabels = {
  brown: "±1%", red: "±2%", green: "±0,5%", blue: "±0,25%",
  violet: "±0,1%", gray: "±0,05%", gold: "±5%",
  silver: "±10%", none: "±20%"
};

const tempcoValues = {
  black: 250, brown: 100, red: 50, orange: 15, yellow: 25,
  green: 20, blue: 10, violet: 5, gray: 1
};

let bands = [];
let selectedBand = null;

function defaultsFor(count) {
  if (count === 4) return ["brown", "black", "red", "gold"];
  if (count === 5) return ["brown", "black", "black", "red", "brown"];
  return ["brown", "black", "black", "red", "brown", "brown"];
}

function digitCount() {
  return bands.length === 4 ? 2 : 3;
}

function roleAt(index) {
  const count = digitCount();
  if (index < count) return "digit";
  if (index === count) return "multiplier";
  if (index === count + 1) return "tolerance";
  return "tempco";
}

function positionsFor(count) {
  if (count === 4) return [105, 155, 225, 305];
  if (count === 5) return [85, 125, 165, 235, 315];
  return [75, 115, 155, 215, 285, 325];
}

function allowedColors(role) {
  if (role === "digit") {
    return ["black", "brown", "red", "orange", "yellow",
            "green", "blue", "violet", "gray", "white"];
  }
  if (role === "multiplier") {
    return ["black", "brown", "red", "orange", "yellow", "green",
            "blue", "violet", "gray", "white", "gold", "silver"];
  }
  if (role === "tolerance") {
    return ["brown", "red", "green", "blue", "violet", "gray",
            "gold", "silver", "none"];
  }
  return ["black", "brown", "red", "orange", "yellow",
          "green", "blue", "violet", "gray"];
}

function renderResistor() {
  const svg = document.getElementById("resistor");
  const positions = positionsFor(bands.length);
  const digits = digitCount();
  const gapX = (positions[digits] + positions[digits + 1]) / 2;

  let html = `
    <defs>
      <marker id="arrowhead" markerWidth="8" markerHeight="8"
              refX="5" refY="3" orient="auto">
        <path d="M0,0 L0,6 L6,3 z" fill="#1769e0"></path>
      </marker>
    </defs>
    <text x="74" y="24" text-anchor="middle" font-size="12"
          font-weight="600" fill="#1769e0">Mulai baca</text>
    <line x1="74" y1="30" x2="95" y2="47" stroke="#1769e0"
          stroke-width="2" marker-end="url(#arrowhead)"></line>

    <line x1="15" y1="95" x2="75" y2="95" stroke="#9aa1aa" stroke-width="8"/>
    <line x1="325" y1="95" x2="385" y2="95" stroke="#9aa1aa" stroke-width="8"/>
    <rect x="58" y="57" width="284" height="76" rx="34"
          fill="#d6a65f" stroke="#a57b43" stroke-width="2"/>
    <path d="M75 69 Q58 95 75 121" fill="none" stroke="#efc787" stroke-width="4"/>
    <path d="M325 69 Q342 95 325 121" fill="none" stroke="#bd8c4d" stroke-width="4"/>

    <line x1="${gapX}" y1="52" x2="${gapX}" y2="138"
          stroke="#1769e0" stroke-width="1.5" stroke-dasharray="4 4"
          opacity="0.7"/>
    <text x="${gapX}" y="151" text-anchor="middle" font-size="10"
          fill="#1769e0">Jarak pemisah</text>
  `;

  bands.forEach((color, i) => {
    const x = positions[i];
    const role = roleAt(i);
    const fill = color === "none" ? "#d6a65f" : colorInfo[color].hex;
    const stroke = i === selectedBand ? "#1769e0" : "#6b4d2a";
    const strokeWidth = i === selectedBand ? 4 : 1;

    html += `
      <g onclick="selectBand(${i})" style="cursor:pointer">
        <rect x="${x - 10}" y="59" width="20" height="72" rx="2"
              fill="${fill}" stroke="${stroke}" stroke-width="${strokeWidth}"
              ${color === "none" ? 'stroke-dasharray="4 3"' : ""}/>
        <text x="${x}" y="174" text-anchor="middle" font-size="11"
              font-weight="600" fill="#344054">Pita ${i + 1}</text>
        <text x="${x}" y="191" text-anchor="middle" font-size="10"
              fill="#586174">${roleNames[role]}</text>
      </g>
    `;
  });

  svg.innerHTML = html;
}

function renderPalette() {
  const palette = document.getElementById("palette");
  const title = document.getElementById("palette-title");

  if (selectedBand === null) {
    title.textContent = "Pilih pita pada gambar";
    palette.innerHTML = "";
    return;
  }

  const role = roleAt(selectedBand);
  title.textContent =
    `Pilih warna untuk pita ${selectedBand + 1} (${roleNames[role]})`;

  palette.innerHTML = allowedColors(role).map(color => {
    const info = colorInfo[color];
    return `
      <button class="color-button" type="button"
              onclick="chooseColor('${color}')">
        <span class="swatch" style="background:${info.hex};
          ${color === "none" ? "border-style:dashed" : ""}"></span>
        <span>${info.name}</span>
      </button>
    `;
  }).join("");
}

function selectBand(index) {
  selectedBand = index;
  document.getElementById("instruction").textContent =
    `Pita ${index + 1} dipilih (${roleNames[roleAt(index)]}). Pilih warnanya di bawah gambar.`;
  renderResistor();
  renderPalette();
}

function chooseColor(color) {
  if (selectedBand === null) return;
  bands[selectedBand] = color;
  renderResistor();
  renderPalette();
  calculate();
}

function formatNumber(value) {
  return Number(value)
    .toPrecision(4)
    .replace(/(\.\d*?[1-9])0+$|\.0+$/, "$1")
    .replace(".", ",");
}

function formatOhms(value) {
  if (value >= 1e9) return `${formatNumber(value / 1e9)} GΩ`;
  if (value >= 1e6) return `${formatNumber(value / 1e6)} MΩ`;
  if (value >= 1e3) return `${formatNumber(value / 1e3)} kΩ`;
  return `${formatNumber(value)} Ω`;
}

function calculate() {
  const result = document.getElementById("result-content");
  const digitCount = bands.length === 4 ? 2 : 3;

  const digitColors = bands.slice(0, digitCount);
  const multiplierColor = bands[digitCount];
  const toleranceColor = bands[digitCount + 1];

  // Pastikan warna untuk setiap pita sudah tersedia sebelum menghitung.
  if (
    digitColors.some(color => digitValues[color] === undefined) ||
    multiplierValues[multiplierColor] === undefined ||
    toleranceValues[toleranceColor] === undefined
  ) {
    result.innerHTML = '<p class="error">Periksa kembali pilihan warna pita.</p>';
    return;
  }

  const digits = Number(digitColors.map(color => digitValues[color]).join(""));
  const resistance = digits * multiplierValues[multiplierColor];
  const tolerance = toleranceValues[toleranceColor];

  const lower = resistance * (1 - tolerance / 100);
  const upper = resistance * (1 + tolerance / 100);

  let html = `
    <p><strong>Nilai nominal:</strong> ${formatOhms(resistance)}</p>
    <p><strong>Warna pita toleransi:</strong> ${colorInfo[toleranceColor].name}</p>
    <p><strong>Toleransi:</strong> ±${formatNumber(tolerance)}%</p>
    <p><strong>Rentang nilai:</strong> ${formatOhms(lower)} – ${formatOhms(upper)}</p>
  `;

  if (bands.length === 6) {
    const tempcoColor = bands[5];
    const tempco = tempcoValues[tempcoColor];

    if (tempco === undefined) {
      result.innerHTML = '<p class="error">Warna pita koefisien suhu tidak valid.</p>';
      return;
    }

    html += `
      <p><strong>Koefisien suhu:</strong> ${tempco} ppm/°C</p>
    `;
  }

  result.innerHTML = html;
}

function renderColorTable() {
  const order = [
    "black", "brown", "red", "orange", "yellow",
    "green", "blue", "violet", "gray", "white", "gold", "silver"
  ];

  document.getElementById("color-table").innerHTML = order.map(color => {
    const info = colorInfo[color];
    const digit = digitValues[color] ?? "—";
    const multiplier = multiplierLabels[color] ?? "—";
    const tolerance = toleranceLabels[color] ?? "—";
    const tempco = tempcoValues[color] ?? "—";

    return `
      <tr>
        <td>
          <span class="color-name">
            <span class="table-swatch" style="background:${info.hex}"></span>
            ${info.name}
          </span>
        </td>
        <td>${digit}</td>
        <td>${multiplier}</td>
        <td>${tolerance}</td>
        <td>${tempco}</td>
      </tr>
    `;
  }).join("") + `
    <tr>
      <td>
        <span class="color-name">
          <span class="table-swatch" style="background:#d6a65f;
            border-style:dashed"></span>
          Tanpa pita
        </span>
      </td>
      <td>—</td><td>—</td><td>±20%</td><td>—</td>
    </tr>
  `;
}

document.getElementById("type").addEventListener("change", event => {
  bands = defaultsFor(Number(event.target.value));
  selectedBand = null;
  document.getElementById("instruction").textContent =
    "Baca dari kiri ke kanan. Pita toleransi diberi jarak lebih jauh dari kelompok pita angka. Klik pita untuk memilih warnanya.";
  renderResistor();
  renderPalette();
  calculate();
});

bands = defaultsFor(4);
renderResistor();
renderPalette();
renderColorTable();
calculate();
</script>
</body>
</html>
"""


def format_resistance(value):
    """Format nilai resistor dengan satuan yang mudah dibaca."""
    if value >= 1_000_000_000:
        amount, unit = value / 1_000_000_000, "GΩ"
    elif value >= 1_000_000:
        amount, unit = value / 1_000_000, "MΩ"
    elif value >= 1_000:
        amount, unit = value / 1_000, "kΩ"
    else:
        amount, unit = value, "Ω"

    text = f"{amount:.4g}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return f"{text.replace('.', ',')} {unit}"


@app.get("/")
def index():
    return render_template_string(PAGE)


@app.post("/api/hitung")
def hitung():
    data = request.get_json(silent=True) or {}
    bands = data.get("bands")

    if not isinstance(bands, list) or len(bands) not in (4, 5, 6):
        return jsonify({"error": "Pilih resistor dengan 4, 5, atau 6 pita."}), 400

    digit_count = 2 if len(bands) == 4 else 3
    digit_bands = bands[:digit_count]
    multiplier_color = bands[digit_count]
    tolerance_color = bands[digit_count + 1]

    if any(color not in DIGIT for color in digit_bands):
        return jsonify({"error": "Warna pita angka tidak valid."}), 400
    if multiplier_color not in MULTIPLIER:
        return jsonify({"error": "Warna pita pengali tidak valid."}), 400
    if tolerance_color not in TOLERANCE:
        return jsonify({"error": "Warna pita toleransi tidak valid."}), 400

    digits = int("".join(str(DIGIT[color]) for color in digit_bands))
    resistance = digits * MULTIPLIER[multiplier_color]
    tolerance = TOLERANCE[tolerance_color]

    tempco = None
    if len(bands) == 6:
        tempco_color = bands[5]
        if tempco_color not in TEMP_COEFFICIENT:
            return jsonify({"error": "Warna pita koefisien suhu tidak valid."}), 400
        tempco = TEMP_COEFFICIENT[tempco_color]

    return jsonify({
        "resistance_ohm": resistance,
        "formatted": format_resistance(resistance),
        "tolerance_percent": tolerance,
        "tempco_ppm": tempco,
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)