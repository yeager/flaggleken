# Flag Explorer (Flaggleken)

A colorful, educational flag learning app designed for children with autism and special educational needs.

## Features

### 🌍 **Regions**
- 🏔️ **Nordic Countries**: Sweden, Norway, Denmark, Finland, Iceland
- 🏰 **European Countries**: Germany, France, Italy, Spain, Netherlands, UK, Switzerland, Austria
- 🌍 **World Countries**: USA, Canada, Japan, Australia, Brazil, China, India, South Africa

### 🎯 **Game Modes**
- 📚 **Learn Mode**: Explore flags with fun facts and capitals
- 🎯 **Easy Quiz**: 2 choices, perfect for beginners
- 🎮 **Medium Quiz**: 4 choices, more challenging
- 🔥 **Hard Quiz**: 6 choices, expert level
- 🎨 **Color Flags**: Paint simplified flag outlines (coming soon!)

### 🏆 **Achievements**
- 🏔️ **Nordic Explorer**: Learn all Nordic flags
- 🏰 **European Expert**: Master European flags  
- 🌍 **World Traveler**: Explore world flags
- ⚡ **Perfect Streak**: 10 correct answers in a row
- 👑 **Flag Master**: Complete all regions

### ♿ **Accessibility**
- **Large Text**: Minimum 16px body text, 24px+ headers for easy reading
- **High Contrast**: Bold colors and thick borders for clarity
- **Large Touch Targets**: 60px+ buttons for motor skill challenges
- **Fun Facts**: Learn interesting information about each country
- **Audio Support**: Text-to-speech for country information
- **Positive Reinforcement**: Achievements and celebrations

## Installation

### Dependencies

```bash
# Ubuntu/Debian
sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 python3-requests

# Fedora
sudo dnf install python3-gobject gtk4-devel libadwaita-devel python3-requests

# TTS (optional but recommended)
sudo apt install piper-tts espeak-ng
```

### From Source

```bash
git clone https://github.com/yeager/flaggleken.git
cd flaggleken
pip install -e .
flaggleken
```

## How to Play

1. **Choose a Region**: Nordic, Europe, or World
2. **Pick a Mode**: Learn, Easy Quiz, Medium Quiz, or Hard Quiz
3. **Start Exploring**: See flags, learn facts, earn achievements!

## License

GNU General Public License v3.0

## Contributing

Contributions welcome! Please ensure accessibility features are maintained.

---

Built with ❤️ for curious young minds.
## Desktop icon installation

The application ships its own scalable desktop icon. Its desktop launchers and matching icon names, including compatibility aliases,
are declared in the Python package metadata.
To install only these assets for an existing local installation:

```sh
PREFIX="$HOME/.local" sh scripts/install-desktop-assets.sh
gtk-update-icon-cache -f -t "$HOME/.local/share/icons/hicolor"
update-desktop-database "$HOME/.local/share/applications"
```

Package builders can use `DESTDIR="$package_root" PREFIX=/usr` with the same
installer. No application binaries or user settings are changed by this script.

## Desktop package release

Run `python3 scripts/build-desktop-release.py --rpm` with gettext, dpkg, RPM and
desktop-file-utils installed. The builder validates launcher/icon pairs, creates
DEB and RPM packages, and writes source, build metadata and SHA-256 checksums.
The **Desktop package release** workflow builds the exact selected commit and
publishes a versioned GitHub release after package validation. Runtime dependencies
are declared in `desktop-release.json`; package installation does not run pip.
