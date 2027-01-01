# GoodWe Inverter for Home Assistant (pwalther fork)

A custom integration that replaces Home Assistant's built-in
[GoodWe integration](https://www.home-assistant.io/integrations/goodwe).
It contains both halves in one repository:

- the integration from [home-assistant/core](https://github.com/home-assistant/core/tree/dev/homeassistant/components/goodwe)
- the [goodwe](https://github.com/marcelblijleven/goodwe) Python library it talks to the inverter with

The library is bundled inside the integration, so a fix to the library takes
effect with the next release of this repository instead of waiting for a
library release and a Home Assistant release.

This is an unofficial fork. It is not affiliated with GoodWe, Home Assistant or
the authors of the upstream projects.

## Installation

Requires Home Assistant 2026.11 or newer.

1. Go to **Settings > Marketplace**.
2. Select **Add from link** in the upper-right corner.
3. Enter `pwalther/homeassistant-goodwe` and select **Add**.
4. Install **GoodWe Inverter (pwalther fork)**. Home Assistant asks you to
   confirm that it replaces the built-in integration.
5. Restart Home Assistant.

The integration keeps the `goodwe` domain and the same entity IDs, so an
inverter that is already set up carries over with its entities and history.
To go back to the built-in integration, uninstall this one and restart.

### Debug logging

The bundled library logs under `custom_components.goodwe`, not `goodwe`:

```yaml
logger:
  logs:
    custom_components.goodwe: debug
```

**Enable debug logging** on the integration page covers both.

## Where the code comes from

| Path | Upstream | Imported from |
| --- | --- | --- |
| `custom_components/goodwe/` | `homeassistant/components/goodwe` in home-assistant/core | 2026.12.3, plus the pull requests listed below |
| `custom_components/goodwe/vendor/` | marcelblijleven/goodwe (whole repository) | `master` at `66dfcdd` (v0.4.10), plus the pull requests listed below |
| `tests/` | `tests/components/goodwe` in home-assistant/core | 2026.11.3, `test_init.py` from 2026.12.3, plus the tests of those pull requests |

Differences from upstream at import time: the integration imports the library
from `.vendor.goodwe` instead of the installed `goodwe` package, and
`manifest.json` carries a version and no PyPI requirement. Nothing else.

The library was added with `git subtree`, including its full history. That is
what makes upstream pull requests mergeable here as real merges.

### Merged library pull requests

These open pull requests of marcelblijleven/goodwe are merged here. Where two
of them touched the same code or test, the merge commit says how it was
resolved.

| PR | What it does |
| --- | --- |
| [112](https://github.com/marcelblijleven/goodwe/pull/112) | ET: smart charging peak power limit setting |
| [133](https://github.com/marcelblijleven/goodwe/pull/133) | Fix ETT eco mode |
| [136](https://github.com/marcelblijleven/goodwe/pull/136) | DTLS transport for newer Wi-Fi/LAN Kit-20 firmware (library only, the integration does not use it yet) |
| [137](https://github.com/marcelblijleven/goodwe/pull/137) | DT: grid connection point sensors and ISO resistance |
| [138](https://github.com/marcelblijleven/goodwe/pull/138) | Support for GW8000M-ES-C10 (ESC platform) |
| [143](https://github.com/marcelblijleven/goodwe/pull/143) | ES: verify eco mode schedule writes, fall back to V1 registers |
| [144](https://github.com/marcelblijleven/goodwe/pull/144) | ET: PV string power ppv5-ppv16 |
| [145](https://github.com/marcelblijleven/goodwe/pull/145) | Modbus/TCP port 502 fallback in `discover()` |
| [150](https://github.com/marcelblijleven/goodwe/pull/150) | Fix hardcoded 100% SoC limit in EcoModeV2 discharge |
| [151](https://github.com/marcelblijleven/goodwe/pull/151) | ET: battery cell-side energy totals, read with a longer battery block (see the fallback below) |
| [152](https://github.com/marcelblijleven/goodwe/pull/152) | ET: `restart()` (library only) |
| [153](https://github.com/marcelblijleven/goodwe/pull/153) | ET: off-grid SoC recovery setting |
| [154](https://github.com/marcelblijleven/goodwe/pull/154) | ET: external Meter 2 power on EHA-G20 |
| [156](https://github.com/marcelblijleven/goodwe/pull/156) | Keep the request lock across retries, count retries per request |
| [159](https://github.com/marcelblijleven/goodwe/pull/159) | ET: keep battery sensors when `battery_mode` briefly reports 0 |
| [162](https://github.com/marcelblijleven/goodwe/pull/162) | DT: single-phase grid export limit read as a block from 40327 |
| [164](https://github.com/marcelblijleven/goodwe/pull/164) | ET: 32-bit power registers and EMS registers 42000-42005 for platform 745/753 and inverters above 30 kW |
| [167](https://github.com/marcelblijleven/goodwe/pull/167) | ES: BP inverters get multi-register settings written one register at a time |
| [169](https://github.com/marcelblijleven/goodwe/pull/169) | ET: full model name from register 45134, e.g. `GW25K-ETA-G20` (see below) |
| [172](https://github.com/marcelblijleven/goodwe/pull/172) | ET: recognise ETA-G20 (`NBG`) as platform 745: mode changes also set the eco mode switch, grid meter energy below 15 kW (the library also offers a Self use mode, the integration does not show it) |
| [173](https://github.com/marcelblijleven/goodwe/pull/173) | ES: eco charge/discharge on BP inverters with ARM firmware below 7 |
| [174](https://github.com/marcelblijleven/goodwe/pull/174) | ET: battery error and warning texts no longer drop the lower 16 bits |
| [179](https://github.com/marcelblijleven/goodwe/pull/179) | ET: keep PV3 on 3-MPPT models below 15 kW |

Not merged:

- [48](https://github.com/marcelblijleven/goodwe/pull/48) (extra ES settings fields): left out on
  purpose; it conflicts with upstream `master`.
- [170](https://github.com/marcelblijleven/goodwe/pull/170) (ES: BP export limit): the
  existing tests fail with it.
- [178](https://github.com/marcelblijleven/goodwe/pull/178) (ET: `modbus` sensor ids):
  no longer accepts `modbus-35303`, which works today.
- [180](https://github.com/marcelblijleven/goodwe/pull/180) (GW8K-ETA-G20): still a
  draft, and it treats every ETA-G20 as 3-MPPT although larger ones report 4.
- [181](https://github.com/marcelblijleven/goodwe/pull/181) (ET: alarm log): only known to
  work on a GW8KN-ET; a GW25K-ETA-G20 answers with an invalid page number.

### Merged integration pull requests

These are merged into Home Assistant core for 2027.1 and included here early:

| PR | What it does |
| --- | --- |
| [198963](https://github.com/home-assistant/core/pull/198963) | Port discovery waits until Home Assistant has started |
| [199309](https://github.com/home-assistant/core/pull/199309) | The device page links to SEMS+ |
| [200071](https://github.com/home-assistant/core/pull/200071) | Reconfigure flow: change the inverter's address in place |

Not included: [189398](https://github.com/home-assistant/core/pull/189398)
(fast charging), because it changes an error that an existing test relies on.

### Library code that exists only here

The aim is to stay a superset of the upstream library: same sensor ids, same
public API, upstream changes merged unmodified. These additions have no upstream
counterpart:

- `ET._read_battery_info()`: PR 151 enlarges the battery read of every ET
  inverter from 24 to 60 registers. If an inverter refuses the longer read, or
  does not answer it while the original read still works, the library goes
  back to the original 24 registers for that connection and leaves out the two
  new sensors. Once the longer read has been answered, behaviour is exactly
  that of PR 151.
- `ET._read_extended_model_name()`: the name of PR 169 ends at the first
  unprintable byte, so an answer that is not text is not taken for a name.
- `Inverter.legacy_model_name`: PR 169 replaces the old ten character name, but
  PR 179 recognises 3-MPPT models by it (`GW10K-ET20`). The old name is kept,
  and the MPPT checks look at both.

## Maintaining

### Merge a pull request of the goodwe library

```shell
bash scripts/merge-library-pr.sh 164
```

or by hand:

```shell
git remote add goodwe-lib https://github.com/marcelblijleven/goodwe.git
git config remote.goodwe-lib.tagOpt --no-tags
git fetch goodwe-lib pull/164/head
git merge --no-ff -Xsubtree=custom_components/goodwe/vendor FETCH_HEAD
```

### Pull in new upstream library commits

```shell
git fetch goodwe-lib master
git merge -Xsubtree=custom_components/goodwe/vendor FETCH_HEAD
```

### Pull in changes to the integration in Home Assistant core

The integration was copied, not merged, so this is a manual diff. In a clone
of home-assistant/core:

```shell
git diff 2026.12.3..dev -- homeassistant/components/goodwe tests/components/goodwe
```

Apply what you want here and update the version in the table above. Core code
on `dev` may use APIs that the Home Assistant release you run does not have
yet.

### Run the tests

Library tests need Python and pyOpenSSL (for the DTLS transport tests):

```shell
pip install pyOpenSSL
cd custom_components/goodwe/vendor
python -m unittest discover -s tests -t .
```

Integration tests need Python 3.14 and the Home Assistant test package:

```shell
pip install -r requirements_test.txt
pytest
```

Both run on every push in GitHub Actions, together with hassfest and the
Marketplace repository checks.

The built-in integration is updated together with Home Assistant core; this
fork is not. As an early warning, the "Next Home Assistant" workflow runs the
integration tests once a week against the newest Home Assistant version,
betas included. If it fails, sync the integration with core (see above)
before upgrading Home Assistant.

### Release

Home Assistant only offers an update when there is a new GitHub release, and
the release tag has to match `version` in
`custom_components/goodwe/manifest.json`.

1. Raise `version` in `manifest.json` and commit.
2. `gh release create 0.1.1 --generate-notes`

## License

- Integration (`custom_components/goodwe/` except `vendor/`, and `tests/`):
  Apache License 2.0, see [LICENSE](LICENSE). Copyright the Home Assistant
  authors.
- Library (`custom_components/goodwe/vendor/`): MIT License, see
  [custom_components/goodwe/vendor/LICENSE](custom_components/goodwe/vendor/LICENSE).
  Copyright Marcel Blijleven and Martin Letenay.
