# FalkosLichtspiel – Reboot

Neustart von FalkosLichtspiel auf dem aktuellen Raytracing-Stand von Gistix:

- **Community Shaders, Zweig `rt-vulkan`** (Gistix-Fork, Basis CS 2.0) – Skyrim läuft dabei über
  DXVK auf Vulkan, das RT-Backend hängt sich direkt an Vulkan.
- **Creation Engine Raytracing (CER)**, erstes öffentliches Release `v0.0.1-d5f0880`.

Beide Stände sind in `sources.lock.json` fest gepinnt und gehören zusammen.

Diese erste Runde ist ein **reiner Upstream-Build** ohne eigene Änderungen. Die alten
FalkosLichtspiel-Modi (RT AO, RT Lights) liegen weiter auf dem Branch `claude/cs19-rt` und sind
hier noch nicht enthalten.

## Installation (MO2)

1. **Neues MO2-Profil** anlegen. Kein anderes Community Shaders, kein altes FalkosLichtspiel und
   keine einzelnen CS-Feature-Addons im selben Profil.
2. `FalkosLichtspiel-Reboot-MO2.zip` über „Mod aus Archiv installieren“ installieren.
3. Voraussetzungen: SKSE, Address Library for SKSE Plugins. Empfohlen: SSE Engine Fixes,
   Crash Logger. Spielversion 1.5.97 oder 1.6.1170 (aktuelles Steam/GOG).
4. Grafikkarte mit Hardware-Raytracing.

Im Spiel: CS-Menü mit **Ende**, dort unter *Raytracing*.

## Bauen

GitHub Actions, Workflow „FalkosLichtspiel Reboot“: baut CS mit dessen eigenem Build-Workflow,
lädt das passende CER-Release und packt beides mit `scripts/package.py` zu einer MO2-Zip.
`FalkosLichtspiel Docs/package-report.json` in der Zip listet Dateien, die CER von CS überschreibt.

## Lizenz

Community Shaders und CER stehen unter GPL-3.0-or-later (mit den Ausnahmen der jeweiligen
Projekte). Quellcode: die gepinnten Commits in `sources.lock.json`.
