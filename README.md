Check a saved NSEC3PARAM line for usable parameters.

![Checks](https://github.com/bde-labs/nsec3param-rr-check/actions/workflows/checks.yml/badge.svg)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)
![Zero dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen)
![MIT](https://img.shields.io/badge/license-MIT-blue)

## Quickstart

Run directly or install with pipx:

```sh
uvx --from git+https://github.com/bde-labs/nsec3param-rr-check nsec3param-rr-check samples/clean.txt
pipx install git+https://github.com/bde-labs/nsec3param-rr-check
nsec3param-rr-check samples/clean.txt
python3 -B -m nsec3param_rr_check samples/clean.txt
```

The clean sample prints:

```text
hash-algorithm: 1
flags: 0
iterations: 0
salt-octets: 0
```

## What it checks

The tool checks the hash algorithm, flags, iterations, and salt of one saved line. It reports errors for unsupported parameters and warns when a valid salt is present. It never prints the salt.

## Scope and non-goals

The input is one saved line, optionally starting with the NSEC3PARAM type. The tool does not query DNS or hash names. It exits 0 for usable parameters, 1 for an invalid line or unusable parameters, and 2 for a usage or file error.

## Contributing

Issues, fixtures, and pull requests are welcome. Run `bash check` before submitting changes.
