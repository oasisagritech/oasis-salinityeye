const components = [
  [
    "shared",
    "EC",
    "Atlas Scientific EC-KIT-1.0",
    236.56,
    "https://ca.robotshop.com/products/atlas-scientific-conductivity-sensor-k-10-kit"
  ],
  [
    "shared",
    "TEMP",
    "Waterproof DS18B20 with 4.7 kΩ resistor",
    7.16,
    "https://www.pishop.ca/product/waterproof-ds18b20-digital-temperature-sensor-extras/"
  ],
  [
    "shared",
    "MCU",
    "Arduino Uno Rev3",
    25.19,
    "https://x2robotics.ca/arduino/arduino-boards"
  ],
  [
    "pi",
    "HOST",
    "Raspberry Pi 5 4 GB Essentials kit",
    165.56,
    "https://www.canakit.com/raspberry-pi-5-4gb.html?cid=CAD"
  ],
  [
    "jetson",
    "HOST",
    "Jetson Orin Nano Super Developer Kit",
    647.99,
    "https://www.canadacomputers.com/en/barebones-mini-pcs/267615/nvidia-jetson-orin-nano-super-developer-kit-945-13766-0000-000.html"
  ],
  [
    "reference",
    "REF",
    "Hanna HI98192 handheld reference meter",
    794.16,
    "https://hannacan.com/product/waterproof-portable-ec-tds-resistivity-salinity-meter-hi98192/"
  ],
  [
    "shared",
    "STD",
    "Certified 1413 µS/cm check standard",
    null,
    "https://plantproducts.com/ca-en/category/outdoor-fruits-and-vegetables-equipment-testing-equipment-hanna-instruments"
  ],
  [
    "shared",
    "SUP",
    "USB A–B data cable / breadboard / jumpers / distilled water / sample cups",
    null,
    "Local electronics and laboratory suppliers"
  ],
  [
    "jetson",
    "BOOT",
    "Jetson-compatible microSD card 64 GB or larger",
    null,
    "Local electronics supplier"
  ]
];
const usd = value => new Intl.NumberFormat("en-US",{style:"currency",currency:"USD",maximumFractionDigits:0}).format(value);
function showBuild() {
  const platform = document.querySelector("input[name=platform]:checked").value;
  const includeReference = document.querySelector("#reference").checked;
  const selected = components.filter(([group]) => group === "shared" || group === platform || (includeReference && group === "reference"));
  document.querySelector("#host").textContent = platform === "pi" ? "Raspberry Pi water logger" : "NVIDIA Jetson water logger";
  document.querySelector("#purpose").textContent = platform === "pi" ? "Recommended first build for offline sampling." : "Use the same USB logger on JetPack, with room for later camera experiments.";
  document.querySelector("#total").textContent = "≈ " + usd(selected.reduce((sum,row) => sum + (row[3] || 0),0));
  const list = document.querySelector("#parts");
  list.replaceChildren();
  for (const [, ,part,price,source] of selected) {
    const item = document.createElement("li");
    const label = document.createElement(source.startsWith("https://") ? "a" : "span");
    if (label.tagName === "A") label.href = source;
    label.textContent = part;
    item.append(label, price == null ? " · needs a local quote" : " · ≈ " + usd(price));
    list.append(item);
  }
  document.querySelector("#extras").textContent = includeReference ? "Use the handheld meter for independent comparison." : "Borrow or rent a calibrated reference meter for validation.";
}
function showCheck() {
  const ec = Number(document.querySelector("#ec").value);
  const error = Math.abs(ec - 1413) / 1413 * 100;
  document.querySelector("#result").textContent = ec + " µS/cm · " + error.toFixed(1) + "% difference · " + (error <= 5 ? "within" : "outside") + " the bench target.";
}
document.querySelectorAll("input[name=platform],#reference").forEach(el => el.addEventListener("change",showBuild));
document.querySelector("#ec").addEventListener("input",showCheck);
showBuild();
showCheck();
