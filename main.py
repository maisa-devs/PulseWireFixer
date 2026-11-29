import subprocess, os
import sys
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea, QMessageBox

def fix_audio(app_id):
    info = subprocess.check_output(["flatpak", "info", "--show-metadata", app_id], text=True).lower()
    paden = [
        os.path.expanduser(f"~/.local/share/flatpak/exports/share/applications/{app_id}.desktop"),
        f"/var/lib/flatpak/exports/share/applications/{app_id}.desktop"
    ]
    for pad in paden:
        if os.path.exists(pad):
            info += open(pad).read().lower()

    if "openjdk" in info or "java" in info:
        subprocess.run(["flatpak", "override", "--user", "--socket=pulseaudio", "--filesystem=xdg-run/pipewire-0", "--device=all", "--env=ALSOFT_DRIVERS=pulse", app_id])
    elif "wine" in info or "game" in info or "sdl" in info or "proton" in info or "emu" in info:
        subprocess.run(["flatpak", "override", "--user", "--socket=pulseaudio", "--filesystem=xdg-run/pipewire-0", "--device=all", "--env=SDL_AUDIODRIVER=pulseaudio", app_id])
    elif "audiovideo" in info or "recorder" in info or "jack" in info or "alsa" in info:
        subprocess.run(["flatpak", "override", "--user", "--socket=pulseaudio", "--filesystem=xdg-run/pipewire-0", "--device=all", "--env=PIPEWIRE_ALSA=1", app_id])
    elif "electron" in info or "chromium" in info or "webengine" in info or "webkit" in info:
        subprocess.run(["flatpak", "override", "--user", "--socket=pulseaudio", "--filesystem=xdg-run/pipewire-0", "--device=all", "--talk-name=org.freedesktop.portal.Desktop", app_id])
    else:
        subprocess.run(["flatpak", "override", "--user", "--socket=pulseaudio", "--filesystem=xdg-run/pipewire-0", "--device=all", app_id])
    subprocess.run(["flatpak", "kill", app_id], stderr=subprocess.DEVNULL)
    print("Audio fixed for:", app_id)
    QMessageBox.information(None, "PulseWireFixer", f"Audio fixed for {app_id}!\nPlease restart the app.")

def reset_audio(app_id):
    subprocess.run(["flatpak", "override", "--user", "--reset", app_id])
    print("Audio reset for:", app_id)
    QMessageBox.information(None, "PulseWireFixer", f"Audio settings reset for {app_id}.")

def restart_pipewire():
    subprocess.run(["systemctl", "--user", "restart", "pipewire", "pipewire-pulse", "wireplumber"])
    print("PipeWire has been successfully reset")
    QMessageBox.information(None, "PulseWireFixer", "PipeWire & WirePlumber restarted!")
app = QApplication(sys.argv)
window = QWidget()
window.setWindowTitle("PulseWireFixer")
window.resize(620, 500)

main_layout = QVBoxLayout(window)

restart_btn = QPushButton("Restart PipeWire (System Audio Fix)")
restart_btn.clicked.connect(restart_pipewire)
main_layout.addWidget(restart_btn)

scroll = QScrollArea()
scroll.setWidgetResizable(True)
list_widget = QWidget()
list_layout = QVBoxLayout(list_widget)

apps = subprocess.check_output(["flatpak", "list", "--app", "--columns=name,application"], text=True)
for regel in apps.splitlines():
    stukjes = regel.split("\t")
    name = stukjes [0]
    app_id = stukjes [1]

    row = QHBoxLayout()
    row.addWidget(QLabel(f"<b>{name}</b> ({app_id})"), stretch=1)

    fix_btn = QPushButton("Fix Audio")
    fix_btn.clicked.connect(lambda checked=False, aid=app_id: fix_audio(aid))
    row.addWidget(fix_btn)

    reset_btn = QPushButton("Reset")
    reset_btn.clicked.connect(lambda checked=False, aid=app_id: reset_audio(aid))
    row.addWidget(reset_btn)

    list_layout.addLayout(row)

scroll.setWidget(list_widget)
main_layout.addWidget(scroll)

window.show()
sys.exit(app.exec())