# UniLED SP611E — compatibility fork

This fork of [monty68/uniled](https://github.com/monty68/uniled/tree/dev_v3)
starts from **`dev_v3` / UniLED 3.0.10** and targets **SP611E on Home Assistant
2026.12.1**. The first compatibility build is **3.0.11**.

**Status:** development branch `fix/ha-2026.12-compat`, not a published release.
The fork's default `main` branch still contains the original upstream code.
Do not install the default branch expecting this fix. HACS release installation
will be documented after an approved merge/tag; this branch is currently for
review and controlled manual deployment only.

## What this build changes

- Fixes light-platform loading after HA removed its `ATTR_COLOR_TEMP` export.
- Reuses UniLED's existing legacy `color_temp` key; it does **not** substitute a
  Kelvin key or change mired/Kelvin conversion semantics.
- Declares `async-timeout`, which UniLED imports directly but current HA core
  does not install by default.
- Preserves the **`uniled` domain**, config entries, entity unique IDs and SP611E
  command protocol. Do not delete/re-add the existing integration.
- Adds offline tests with real HA modules for all seven entity-platform imports,
  SP611E RGB state, power/RGB/effect packets, entity identity and temperature
  compatibility. The documented upstream status frame is a test fixture, not a
  fabricated live-device result.

**Verification scope:** software regression tests against HA 2026.12.1 and Python
3.14.2 or newer in the 3.14 series. No hardware control has been exercised by the
suite, and the inherited support list below is not a claim that this fork has
hardware-tested other controllers. The suite blocks outbound network and BLE
connection/scanning operations. Five dependency deprecation warnings from HA and
`backoff` are currently visible and do not fail the suite.

## Run the checks

Use a disposable development environment, not the live HA environment:

```bash
python3.14 -m venv .venv
. .venv/bin/activate
python -m pip install --require-hashes -r requirements_test.lock
python -m pytest -q --tb=short
python -m compileall -q custom_components/uniled tests
```

The lock includes the optional HA Bluetooth/USB/Supervisor import dependencies;
installing only the `homeassistant` package is insufficient. To refresh the lock
after an intentional dependency change:

```bash
uv pip compile --python-version 3.14.2 --generate-hashes \
  --constraint .venv/lib/python3.14/site-packages/homeassistant/package_constraints.txt \
  --output-file requirements_test.lock requirements_test.txt
```

The lock is resolved under the target HA package constraints, not just PyPI's
unconstrained dependency resolution. Runtime requirements do not redeclare
`cryptography`, because it is already managed by HA core.

For HACS validation, the fork owner must also enable **Issues** in repository
Settings and add repository topics such as `home-assistant` and `hacs` in the
GitHub About panel. These are repository settings, not integration code. A
repository-scoped deploy key cannot change those settings.

## Controlled installation and rollback

Installation is a separate approval step. Development/CI never installs into HA,
restarts HA, pairs the controller or changes a light.

1. Record the approved **exact commit** and current installed version. Back up
   the complete live `custom_components/uniled` directory outside that directory
   and take a Home Assistant configuration backup. Keep the existing config entry
   and entity/device registries; never publish those files because they can
   contain sensitive data.
2. Download/archive that exact commit, not a moving branch or this repository's
   default branch. Stage the complete `custom_components/uniled` directory and
   compare it with the reviewed commit before replacing the live directory.
3. Check how HACS currently manages UniLED. Prevent an upstream auto-update from
   overwriting a manually deployed fork; do not install two copies under the same
   domain. Migrate HACS repository tracking explicitly once a release exists.
4. Agree a maintenance window, replace only the component directory, and restart
   **HA Core only** if required to load changed Python modules. Do not restart
   Proxmox, MQTT, Zigbee2MQTT or the Bluetooth adapter. A simple integration reload
   may retain old imported Python modules and is not proof the new code loaded.
5. Verify the loaded version, successful UniLED setup, existing `light.sp611e`
   availability and unchanged entity IDs. Check logs for setup errors. Only after
   approval, perform a small real-device control check and restore its prior state.
6. If setup fails, restore the backed-up **complete** component directory and
   restart HA Core in the same agreed window. Preserve logs; do not delete the
   integration, re-pair the device or modify unrelated services as a workaround.

## Attribution

Original UniLED code is by Phil M / monty68 and contributors, under the MIT
license. This fork retains the original [LICENSE](LICENSE) and acknowledgements.
The reference documentation below describes upstream behavior.

---

[![hacs_badge](https://img.shields.io/badge/HACS-Default-41BDF5.svg?style=for-the-badge)](https://github.com/hacs/integration)
[![BuyMeCoffee][buymecoffeebadge]][buymecoffee]
[![GitHub Release][releases-shield]][releases]
[![GitHub Activity][commits-shield]][commits]
[![License][license-shield]][license]

# ![HA][ha-logo] UniLED - The Universal Light Controller

### UniLED supports the following range of BLE/WiFi LED controllers:

### 📱LED Chord
  - **SP107E** - SPI RGB(W) Controller

### 📱LED Hue
  - **SP110E** - SPI RGB(W) Controller

### 📱BanlanX
  - **SP601E** / **SP602E** / **SP608E** - Multi Channel SPI RGB Controllers
  - **SP611E** - SPI RGB Controller
  - **SP613E** - PWM RGB Controller
  - **SP614E** - PWM RGBW Controller
  - **SP6117** - SPI RGBW Controller
  - **SP620E** - USB SPI RGB Mini Controller
  - **SP621E** - Mini SPI RGB Controller
  - **SP623E** - Mini PWM RGB Controller
  - **SP624E** - Mini PWM RGBW Controller
  - **SP530E** / **SP630E** - PWM/SPI RGB, RGBW, RGBCCT Controller
  - **SP631E** / **SP641E** - PWM Single Color Controllers
  - **SP632E** / **SP642E** - PWM CCT Controllers
  - **SP633E** / **SP643E** - PWM RGB Controllers
  - **SP634E** / **SP644E** - PWM RGBW Controllers
  - **SP635E** / **SP645E** - PWM RGBCCT Controllers
  - **SP636E** / **SP646E** - SPI Single Color Controllers
  - **SP637E** / **SP647E** - SPI CCT Controllers
  - **SP538E** / **SP548E** / **SP638E** / **SP648E** - SPI RGB Controllers
  - **SP539E** / **SP549E** / **SP639E** / **SP649E** - SPI RGBW Controllers
  - **SP63AE** / **SP64AE** - SPI RGBCCT Controllers
  - **SP63BE** / **SP64BE** - SPI RGB+1CH PWM Controllers
  - **SP63CE** / **SP64CE** - SPI RGB+2CH PWM Controllers

#### 💡Hints and Tips
1. For those devices that support "Effect Length", set the length to the number of LEDS.
  
#### 🧐 Notes:
1. These devices only support a single bluetooth connection at any one time. If you connect via the app, then HA will not be able to connect and visa versa, when HA is connected and controlling the device, you will not be able to connect to it via the app.
2. For those devices that support custom effects, such as the SP630E, UniLED only supports selecting the custom effect, you will have to disable the device in HA and use the android or IOS app to configure it first, then renable in HA.
3. HA will report certain entities, such as Effect Speed as being unavailable when the chosen effect does not support it, for example when using a solid effect, the effect speed will show as unavailable until a dynamic effect is selected. 

### 📱Hao Deng
#### **Basic** support for Hao Deng/Zengge BLE Mesh devices.
---

## 🚀 Installation

### HACS Automated Installation

You can install this component through [HACS](https://hacs.xyz/) to easily receive updates.

After installing HACS, visit the HACS _Integrations_ pane and add `https://github.com/monty68/uniled` as an `Integration` by following [these instructions](https://hacs.xyz/docs/faq/custom_repositories/). You'll then be able to install it through the _Integrations_ pane.

### Manual Installation

1. Using the tool of choice open the directory (folder) for your HA configuration (where you find `configuration.yaml`).
2. If you do not have a `custom_components` directory (folder) there, you need to create it.
3. In the `custom_components` directory (folder) create a new folder called `uniled`.
4. Download _all_ the files from the `custom_components/uniled/` directory (folder) in this repository.
5. Place the files you downloaded in the new directory (folder) you created.
6. Restart Home Assistant
7. In the HA UI go to "Settings" -> "Devices & Services" -> "Integrations" click "+" and search for "Universal Light Controller"

### ✍️ Adding Devices and Model Identification Issues

UniLED does it's best to identify the exact model through a number of different mechanisms, however
if you are having difficulty adding a device, especially where it fails to identify the model. Then,
first try using the applicable Android/IOS app and ensure the device name is set to match the devices
model then attempt adding the device into Home Assistant. If it still fails, enable debugging (see below) in Home Assistant, re-attempt adding the device, then open an issue attaching the debug log 
output to assist with further invetigation.

## 🪲 Debugging

To debug the integration, add the following to your `configuration.yaml`

```yaml
logger:
  default: warning
  logs:
    custom_components.uniled: debug
```

## 🙋 Contributions are always welcomed!

If you want to contribute to UniLED, please read the [Contribution guidelines](CONTRIBUTING.md)

## 🎉 Acknowledgements
[SleepyNinja](https://github.com/SleepyNinja0o) for the great work deciphering and developing code for Zengge BLE Mesh devices and which has been used as a basis to implement support in UniLED.

***

[uniled]: https://github.com/monty68/uniled
[ha-logo]: docs/img/ha-logo-32x32.png
[user_profile]: https://github.com/monty68
[maintenance-shield]: https://img.shields.io/badge/maintainer-Monty-blue.svg?style=for-the-badge
[buymecoffee]: https://www.buymeacoffee.com/monty68
[buymecoffeebadge]: https://img.shields.io/badge/buy%20me%20a%20coffee-donate-yellow.svg?style=for-the-badge
[hacsbadge]: https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge
[releases-shield]: https://img.shields.io/github/v/release/monty68/uniled?display_name=release&include_prereleases&style=for-the-badge
[releases]: https://github.com/monty68/uniled/releases
[commits-shield]: https://img.shields.io/github/last-commit/monty68/uniled?style=for-the-badge
[commits]: https://github.com/monty68/uniled/commits/main
[license]: https://github.com/monty68/uniled/blob/main/LICENSE
[license-shield]: https://img.shields.io/github/license/monty68/uniled.svg?style=for-the-badge
