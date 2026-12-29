const components = [
  [
    "shared",
    "EC",
    "Atlas Scientific EC-KIT-1.0",
    259.99,
    "https://atlas-scientific.com/kits/conductivity-k-1-0-kit/"
  ],
  [
    "shared",
    "TEMP",
    "Waterproof DS18B20 with 4.7 kΩ resistor (Adafruit 381)",
    9.95,
    "https://www.adafruit.com/product/381"
  ],
  [
    "shared",
    "MCU",
    "Arduino Uno Rev3",
    27.6,
    "https://www.sparkfun.com/arduino-uno-r3.html"
  ],
  [
    "pi",
    "HOST",
    "Raspberry Pi 5 4 GB",
    110.0,
    "https://www.pishop.us/product/raspberry-pi-5-4gb/"
  ],
  [
    "pi",
    "PSU",
    "Official Raspberry Pi 27 W USB-C power supply (US plug)",
    12.95,
    "https://www.pishop.us/product/raspberry-pi-27w-usb-c-power-supply-white-us/"
  ],
  [
    "pi",
    "SD",
    "Official Raspberry Pi 32 GB microSD card",
    19.95,
    "https://www.pishop.us/product/raspberry-pi-sd-card-32gb/"
  ],
  [
    "pi",
    "CASE",
    "Official Raspberry Pi 5 case with fan",
    12.0,
    "https://www.adafruit.com/product/5816"
  ],
  [
    "pi",
    "RTC",
    "Raspberry Pi 5 RTC battery (rechargeable ML-2020 coin cell with plug) for the clock",
    5.0,
    "https://www.adafruit.com/product/5817"
  ],
  [
    "reference",
    "REF",
    "Hanna HI98192 handheld reference meter",
    949.99,
    "https://hannainst.com/hi98192-waterproof-portable-ec-tds-resistivity-salinity-meter.html"
  ],
  [
    "shared",
    "STD",
    "Hanna HI7031L 1413 µS/cm conductivity standard 500 mL",
    21.99,
    "https://hannainst.com/hi7031l.html"
  ],
  [
    "shared",
    "CHK",
    "Oakton 2764 µS/cm conductivity standard 500 mL for the kit check",
    null,
    "https://www.fishersci.com/shop/products/conductivity-tds-soln-2764us/13300113"
  ],
  [
    "shared",
    "USB",
    "USB A–B data cable 1 m",
    3.95,
    "https://www.adafruit.com/product/62"
  ],
  [
    "shared",
    "BRD",
    "Full-size breadboard 830 points",
    5.95,
    "https://www.adafruit.com/product/239"
  ],
  [
    "shared",
    "JMP",
    "Male–male jumper wires (pack of 40)",
    3.95,
    "https://www.adafruit.com/product/758"
  ],
  [
    "shared",
    "WATER",
    "Distilled water 1 US gallon (for rinsing)",
    1.37,
    "https://www.walmart.com/ip/10315382"
  ],
  [
    "shared",
    "CUP",
    "100 mL polypropylene beakers (pack of 100) for fresh portions",
    24.69,
    "https://www.zoro.com/zoro-select-tri-pour-beaker-polypropylene-low-form-100-ml-35-fl-oz-capacity-not-rated-100-pk-btc0100/i/G5743491/"
  ]
];
const usd = value => new Intl.NumberFormat("en-US",{style:"currency",currency:"USD",maximumFractionDigits:0}).format(value);
function showBuild() {
  const platform = "pi";
  const includeReference = document.querySelector("#reference").checked;
  const selected = components.filter(([group]) => group === "shared" || group === platform || (includeReference && group === "reference"));
  document.querySelector("#host").textContent = "Raspberry Pi water logger";
  document.querySelector("#purpose").textContent = "For offline sampling.";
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
  const error = Math.abs(ec - 2764) / 2764 * 100;
  document.querySelector("#result").textContent = ec + " µS/cm · " + error.toFixed(1) + "% difference · " + (error <= 5 ? "within" : "outside") + " the bench target.";
}
document.querySelectorAll("input[name=platform],#reference").forEach(el => el.addEventListener("change",showBuild));
document.querySelector("#ec").addEventListener("input",showCheck);
showBuild();
showCheck();
