# ADR 0003 – XML-RPC parsing without defusedxml

- Status: accepted (risk accepted, reviewed every Python upgrade)
- Date: 2026-12-17

## Context

Bandit reports B411 (High) for `xmlrpc.client` imports in `zinnia/ping.py`
and `zinnia/xmlrpc/metaweblog.py`: XML from the network is parsed with the
standard library, which historically was vulnerable to entity-expansion
attacks. The usual fix is `defusedxml.xmlrpc.monkey_patch()`.

## Decision

Do not add defusedxml; keep the standard library parser and mark the imports
as reviewed (`# nosec B411`).

## Reasons

- Since CPython 3.7.1/3.8 the bundled expat (>= 2.4.1) rejects *billion laughs*
  and *quadratic blowup*; this project requires Python >= 3.10, and the
  CPython 3.12/3.13 builds tested here ship expat 2.8.1
  (`python -c "import pyexpat; print(pyexpat.EXPAT_VERSION)"`).
- `xmlrpc.client` uses expat without external-entity resolution, so XXE and
  external DTD retrieval do not apply.
- `xmlrpc.client.gzip_decode` limits decompressed size (20 MiB).
- defusedxml's last release is 0.7.1 (2021-03); adding another unmaintained
  dependency would contradict the goal of this project.

## Review trigger

Re-evaluate when the Python minor version changes or when an expat CVE is
published (pip-audit does not cover the interpreter: the Docker base image is
rebuilt weekly by CI to pick up patched python:3.12-slim images).
