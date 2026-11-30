# Security

OneCode is open source under the MIT license and is maintained by DeepLime, not as a community project. Security fixes are published for the latest 2.x release, and for the 1.3.x line until 30 June 2027.

## Supported versions

| Version | Security fixes |
| ------- | -------------- |
| 2.x     | Latest release |
| 1.3.x   | Until 30 June 2027 |
| < 1.3   | None. Upgrade to the latest 1.3.x or to 2.x. |

1.3.1 is the last 1.x release. A security fix, if one is needed, ships as a 1.3.x patch release.

## Reporting a vulnerability

Report a vulnerability in OneCode through [GitHub private vulnerability reporting](https://github.com/deeplime-io/onecode/security/advisories/new).

Do not open a public issue, and do not file the report in the GitHub Advisory Database. A public report discloses the problem before a fix is available.

DeepLime acknowledges the report, prepares a fix on the maintained line, and releases it. After that release, DeepLime publishes a GitHub Security Advisory. That publication is what enters the public advisory database and OSV.

If the vulnerability is actively exploited, DeepLime also reports it through the CRA single reporting platform operated with ENISA. That duty applies from 11 September 2026. An early warning is due within 24 hours of learning that exploitation is underway, followed by the fuller notification the platform requires.

## Dependency monitor

Issues labeled [`cra-vulnerability`](https://github.com/deeplime-io/onecode/issues?q=is%3Aissue+is%3Aopen+label%3Acra-vulnerability) are opened by the scheduled scan of release SBOMs. They record published advisories that intersect a released dependency range. They are not the channel for reporting a new vulnerability in OneCode.

Each published GitHub release carries a CycloneDX file named `onecode-<version>.cdx.json`.

## Provenance

OneCode 2.x is uploaded to PyPI by the [publish workflow](https://github.com/deeplime-io/onecode/blob/2.x/.github/workflows/publish.yml) of this repository when a GitHub release is published, through PyPI trusted publishing: no PyPI token is stored anywhere. Each file on PyPI carries a [PEP 740](https://peps.python.org/pep-0740/) attestation that ties it to the workflow run and commit that built it. PyPI shows it on the file's page, and [`pypi-attestations`](https://pypi.org/project/pypi-attestations/) checks it:

```bash
pypi-attestations verify pypi --repository https://github.com/deeplime-io/onecode \
  pypi:onecode-<version>-py3-none-any.whl
```

Releases up to 2.0.0rc2, the 1.x line included, were uploaded by hand and carry no attestation.
