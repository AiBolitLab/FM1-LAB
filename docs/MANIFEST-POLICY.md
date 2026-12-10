# Manifest policy

RIGHTS.json lists every shipped file except itself and SHA256SUMS.txt, including SHA-256, license, source provenance and local source SHA when copied. RIGHTS.json and SHA256SUMS.txt are generated AiBolitLab metadata under GPL-3.0-only. SHA256SUMS.txt covers every shipped file except itself. The Git commit pins this final checksum file. This avoids self-referential hashes.
