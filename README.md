# Demo Device for Home Assistant

**English** | [Deutsch](#deutsch)

A custom integration for [Home Assistant](https://www.home-assistant.io/) that connects a **simulated** climate sensor with a fan over a local API. The simulated device is a small Python program and part of this repository.

This is a learning project. You do not need any hardware, and it does not work with real devices. It can serve as a small example of how an integration is built.

This project is not affiliated with or endorsed by Home Assistant.

## What it does

| Entity | Type | Description |
|---|---|---|
| Temperature | `sensor` | Made-up value between 20 and 23 °C |
| Humidity | `sensor` | Made-up value between 42 and 54 % |
| Fan | `fan` | Can be turned on and off |

Home Assistant reads the values every 30 seconds. After you switch the fan, the new state is shown at once.

## Requirements

- Home Assistant 2026.10.4 or newer
- The simulated device, running on a computer that Home Assistant can reach (tested with Python 3.14)

## 1. Start the simulated device

```bash
git clone https://github.com/stubencode/ha-demo-device.git
cd ha-demo-device
python3 -m venv .venv
.venv/bin/pip install aiohttp
.venv/bin/python simulator/demo_device.py
```

On Ubuntu and Debian, install the package `python3-venv` first.

The device now runs on `127.0.0.1`, port `8765`, with the access code `demo-1234`. Press `Ctrl + C` to stop it.

By default, only programs on the same computer can reach the device. If Home Assistant runs on another computer, start the device with your own access code and allow connections from your network:

```bash
DEMO_DEVICE_ACCESS_CODE="your-own-code" .venv/bin/python simulator/demo_device.py --host 0.0.0.0
```

> [!WARNING]
> The connection is not encrypted. Use this only in a network you trust, and never make the device reachable from the internet.

## 2. Install the integration

**Home Assistant 2026.11 or newer (Marketplace)**

1. Go to **Settings** > **Marketplace** and select **Add from link**.
2. Enter `https://github.com/stubencode/ha-demo-device` and select **Add**. You need to connect a GitHub account for this.
3. Open **Demo Device** in the list and select **Install**.

**Home Assistant 2026.10 with HACS**

1. Open HACS, select the three dots in the upper-right corner, then **Custom repositories**.
2. Enter `https://github.com/stubencode/ha-demo-device`, select the type **Integration**, then **Add**.
3. Open **Demo Device**, download it and restart Home Assistant.

**Manually**

1. Copy the folder `custom_components/demo_device` into the folder `custom_components` of your Home Assistant configuration.
2. Restart Home Assistant.

## 3. Set it up

1. Go to **Settings** > **Devices & services** > **Add integration** and search for **Demo Device**.
2. Fill in the fields:

| Field | Description | Example |
|---|---|---|
| Host | Hostname or IP address of the device, without `http://` | `127.0.0.1` |
| Port | Network port of the device | `8765` |
| Access code | The code the device was started with | `demo-1234` |

There are no further settings.

## Troubleshooting

| Problem | Solution |
|---|---|
| "Could not connect to the device" | Check that the device is running, and that host and port are correct. If Home Assistant runs on another computer or in a container, `127.0.0.1` does not work. |
| "The access code is not correct" | Enter the code the device was started with. |
| Entities are unavailable | The device is not reachable. The values return on their own once it is running again. |
| Home Assistant asks for a new access code | The device was started with a different code. Enter the new one. |

If you report a problem, [open an issue](https://github.com/stubencode/ha-demo-device/issues) and attach the diagnostics file. You can download it from the device page.

## Privacy

- The integration only talks to the device you enter. It uses no cloud and sends no data to the author.
- The access code is stored in your Home Assistant configuration.
- Access code, host and device ID are removed from the diagnostics file. Still, have a look at the file before you share it.

## Removing the integration

1. Go to **Settings** > **Devices & services** > **Demo Device**.
2. Select the three dots next to the entry, then **Delete**.
3. Uninstall **Demo Device** in the Marketplace or in HACS. If you installed it manually, delete the folder `custom_components/demo_device`.
4. Restart Home Assistant.

## Development

```bash
python3.14 -m venv .venv-test
.venv-test/bin/pip install -r requirements_test.txt
.venv-test/bin/pip install -r requirements_test.txt -c .venv-test/lib/python3.14/site-packages/homeassistant/package_constraints.txt
.venv-test/bin/ruff check .
.venv-test/bin/pytest
```

Changes are listed in the [changelog](CHANGELOG.md).

## License

[MIT](LICENSE)

---

# Deutsch

Eine Custom Integration für [Home Assistant](https://www.home-assistant.io/), die einen **simulierten** Klimasensor mit Lüfter über eine lokale API verbindet. Das simulierte Gerät ist ein kleines Python-Programm und liegt in diesem Repository.

Das ist ein Lernprojekt. Du brauchst keine Hardware, und es funktioniert nicht mit echten Geräten. Es kann als kleines Beispiel dienen, wie eine Integration aufgebaut ist.

Dieses Projekt steht in keiner Verbindung zu Home Assistant und wird nicht von Home Assistant unterstützt.

## Was es kann

| Entität | Typ | Beschreibung |
|---|---|---|
| Temperatur | `sensor` | Erfundener Wert zwischen 20 und 23 °C |
| Luftfeuchtigkeit | `sensor` | Erfundener Wert zwischen 42 und 54 % |
| Lüfter | `fan` | Lässt sich ein- und ausschalten |

Home Assistant liest die Werte alle 30 Sekunden. Wenn du den Lüfter schaltest, wird der neue Zustand sofort angezeigt.

## Voraussetzungen

- Home Assistant 2026.10.4 oder neuer
- Das simulierte Gerät auf einem Computer, den Home Assistant erreichen kann (getestet mit Python 3.14)

## 1. Simuliertes Gerät starten

```bash
git clone https://github.com/stubencode/ha-demo-device.git
cd ha-demo-device
python3 -m venv .venv
.venv/bin/pip install aiohttp
.venv/bin/python simulator/demo_device.py
```

Unter Ubuntu und Debian musst du zuerst das Paket `python3-venv` installieren.

Das Gerät läuft jetzt auf `127.0.0.1`, Port `8765`, mit dem Zugangscode `demo-1234`. Mit `Ctrl + C` beendest du es.

Standardmässig erreichen nur Programme auf demselben Computer das Gerät. Läuft Home Assistant auf einem anderen Computer, starte das Gerät mit einem eigenen Zugangscode und erlaube Verbindungen aus deinem Netzwerk:

```bash
DEMO_DEVICE_ACCESS_CODE="dein-eigener-code" .venv/bin/python simulator/demo_device.py --host 0.0.0.0
```

> [!WARNING]
> Die Verbindung ist nicht verschlüsselt. Verwende das nur in einem Netzwerk, dem du vertraust, und mach das Gerät nie aus dem Internet erreichbar.

## 2. Integration installieren

**Home Assistant 2026.11 oder neuer (Marketplace)**

1. Gehe zu **Einstellungen** > **Marketplace** und wähle die Schaltfläche zum Hinzufügen per Link (**Add from link**).
2. Gib `https://github.com/stubencode/ha-demo-device` ein und füge es hinzu. Dafür musst du ein GitHub-Konto verbinden.
3. Öffne **Demo Device** in der Liste und installiere es.

**Home Assistant 2026.10 mit HACS**

1. Öffne HACS, klicke oben rechts auf die drei Punkte und dann auf **Benutzerdefinierte Repositories**.
2. Gib `https://github.com/stubencode/ha-demo-device` ein, wähle den Typ **Integration** und füge es hinzu.
3. Öffne **Demo Device**, lade es herunter und starte Home Assistant neu.

**Von Hand**

1. Kopiere den Ordner `custom_components/demo_device` in den Ordner `custom_components` deiner Home-Assistant-Konfiguration.
2. Starte Home Assistant neu.

## 3. Einrichten

1. Gehe zu **Einstellungen** > **Geräte & Dienste** > **Integration hinzufügen** und suche **Demo Device**.
2. Fülle die Felder aus:

| Feld | Beschreibung | Beispiel |
|---|---|---|
| Host | Hostname oder IP-Adresse des Geräts, ohne `http://` | `127.0.0.1` |
| Port | Netzwerk-Port des Geräts | `8765` |
| Zugangscode | Der Code, mit dem das Gerät gestartet wurde | `demo-1234` |

Weitere Einstellungen gibt es nicht.

## Fehlerbehebung

| Problem | Lösung |
|---|---|
| „Keine Verbindung zum Gerät“ | Prüfe, ob das Gerät läuft und ob Host und Port stimmen. Läuft Home Assistant auf einem anderen Computer oder in einem Container, funktioniert `127.0.0.1` nicht. |
| „Der Zugangscode ist nicht korrekt“ | Gib den Code ein, mit dem das Gerät gestartet wurde. |
| Entitäten sind nicht verfügbar | Das Gerät ist nicht erreichbar. Sobald es wieder läuft, kommen die Werte von selbst zurück. |
| Home Assistant verlangt einen neuen Zugangscode | Das Gerät wurde mit einem anderen Code gestartet. Gib den neuen ein. |

Wenn du ein Problem melden möchtest, [öffne ein Issue](https://github.com/stubencode/ha-demo-device/issues) und hänge die Diagnose-Datei an. Du kannst sie auf der Geräte-Seite herunterladen.

## Datenschutz

- Die Integration spricht nur mit dem Gerät, das du einträgst. Sie nutzt keine Cloud und sendet keine Daten an den Autor.
- Der Zugangscode wird in deiner Home-Assistant-Konfiguration gespeichert.
- Zugangscode, Host und Geräte-ID werden aus der Diagnose-Datei entfernt. Schau die Datei trotzdem an, bevor du sie teilst.

## Integration entfernen

1. Gehe zu **Einstellungen** > **Geräte & Dienste** > **Demo Device**.
2. Klicke beim Eintrag auf die drei Punkte und dann auf **Löschen**.
3. Deinstalliere **Demo Device** im Marketplace oder in HACS. Hast du es von Hand installiert, lösche den Ordner `custom_components/demo_device`.
4. Starte Home Assistant neu.

Alle Änderungen stehen im [Changelog](CHANGELOG.md) (auf Englisch). Lizenz: [MIT](LICENSE)
