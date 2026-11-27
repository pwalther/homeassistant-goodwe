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
| `custom_components/goodwe/` | `homeassistant/components/goodwe` in home-assistant/core | `dev` at `3f5a799` (identical to 2026.11.3 plus the change that disables the timestamp sensor by default) |
| `custom_components/goodwe/vendor/` | marcelblijleven/goodwe (whole repository) | `master` at `66dfcdd` (v0.4.10) |
| `tests/` | `tests/components/goodwe` in home-assistant/core | 2026.11.3 |

Differences from upstream at import time: the integration imports the library
from `.vendor.goodwe` instead of the installed `goodwe` package, and
`manifest.json` carries a version and no PyPI requirement. Nothing else.

The library was added with `git subtree`, including its full history. That is
what makes upstream pull requests mergeable here as real merges.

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
git diff 3f5a799..dev -- homeassistant/components/goodwe tests/components/goodwe
```

Apply what you want here and update the commit in the table above. Core code
on `dev` may use APIs that the Home Assistant release you run does not have
yet.

### Run the tests

Library tests need nothing but Python:

```shell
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
