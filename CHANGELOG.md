# Changelog

All notable changes to `markdown_decision_process` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Calendar Versioning](https://calver.org/).

## [Unreleased]

### Fixed

- Report malformed render manifests and missing source or output digest maps.
- Reject stale manuscript renders when the configuration or bibliography changes.
- Use the prose order from `Document.get_paragraphs()` for splitting and
  merging. Preserve headings, list blocks, fenced code and surrounding line
  endings. Joining adjacent paragraphs inserts one space.

- Keep bold and italic markers independent and resume state IDs after loading JSON or graph files.
- Skip disabled plugins during discovery and explicit registration. Remove their hooks and operations on reconfiguration.
- Use the public document, plugin and plotting APIs in examples and contributor guides.
- Document manual verification for tests, documentation and manuscript builds while Actions is disabled.

## [2026.12.29] (planned)

### Changed

- Use calendar versions for development. Keep existing release identifiers.

## [0.3.0] - 2026-12-26

### Added

- Docxology public-repository standard surfaces: `docs/`, `docs/manuscript/`,
  `docs/api/`, `docs/guides/`, verification notes, citation metadata, tests/CI
  baseline, and version alignment.
