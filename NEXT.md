# Plan: Demo Device

## Ziel

Eine kleine, saubere Home-Assistant-Integration als Lernprojekt. Sie verbindet ein simuliertes Gerät (Klimasensor mit Lüfter) über eine lokale API mit Home Assistant.

Name: „Demo Device“, Domain: `demo_device` (am 26.12.2026 weder in HA Core noch in der HACS-Liste vergeben).

## Version 1 (0.1.0)

### Simuliertes Gerät

- [x] Kleines Python-Programm mit lokaler HTTP-API
- [x] Liefert Temperatur und Luftfeuchtigkeit (erfundene, leicht schwankende Werte)
- [x] Lüfter ein- und ausschalten
- [x] Verlangt einen Zugangscode (nur erfundene Beispielwerte)
- [x] Standardmässig nur vom eigenen PC erreichbar

### Integration

- [x] Einrichtung über die Oberfläche: Host, Port, Zugangscode
- [x] Verständliche Fehler: nicht erreichbar, falscher Code, schon eingerichtet
- [x] Neuen Zugangscode eingeben, wenn der alte nicht mehr gilt (Reauth)
- [x] Entitäten: Temperatur (`sensor`), Luftfeuchtigkeit (`sensor`), Lüfter (`fan`, nur ein/aus)
- [x] Abfrage alle 30 Sekunden
- [x] Texte auf Englisch und Deutsch
- [x] Diagnose-Daten ohne Zugangscode
- [x] Tests, Ziel: Bronze-Regeln der Integration Quality Scale
- [x] Installation über den Marketplace in einer Test-Instanz geprüft (28.12.2026)

## Einstellung oder fest?

| Funktion | Entscheid | Grund |
|---|---|---|
| Host, Port, Zugangscode | bei der Einrichtung | je Gerät verschieden |
| Abfrage-Intervall | fest, 30 Sekunden | einfach halten |
| Temperatur-Einheit | keine eigene Einstellung | rechnet Home Assistant selbst um |

Version 1 braucht damit keinen Options Flow.

## Spätere Ideen

- Lüfter-Geschwindigkeit in Prozent
- Automatik: Lüfter schaltet ab einer Temperatur selbst ein
- Host und Port nachträglich ändern (Reconfigure)
- Gerät automatisch im Netzwerk finden
- Python-Bibliothek auf PyPI auslagern
- `pip-audit` in die automatischen Prüfungen aufnehmen (sucht bekannte Sicherheitslücken in Paketen)
- Update von einer Version auf die nächste über den Marketplace testen

## Geklärte Fragen

- Icon: liegt im Integrationsordner unter `brand/`.
- Veröffentlichung: Der Marketplace ist seit Home Assistant 2026.11 eingebaut. Das Repository lässt sich dort per Link hinzufügen.

## Offene Fragen

- Welche Idee kommt in Version 0.2.0?
