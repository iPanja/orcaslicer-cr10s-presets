# CR-10S OrcaSlicer presets

Standard profiles for a 2018 Creality CR-10S with a 0.4 mm nozzle, a Bowden extruder, and Hatchbox PLA.

| Preset | Select |
| --- | --- |
| Printer | Creality CR-10S 0.4 nozzle |
| Process | CR-10S 0.20 mm Standard |
| Filament | CR-10S Hatchbox PLA Standard |

The filament preset uses 210 °C for the first layer and 205 °C afterward. The process uses Arachne walls, slower overhangs, and a 25 mm/s external bridge speed. It defaults to supports off. Enable support where a model needs it.

## Install on another device

Use OrcaSlicer 2.5.3, the version used to validate these profiles, or a compatible version. Open OrcaSlicer once so it creates its configuration folder, then quit it. Clone this repository or select **Code → Download ZIP** on GitHub and extract the archive. From that folder, run the installer with Python 3.8 or newer. It needs no dependencies or administrator access.

```sh
python3 install_profiles.py --dry-run
python3 install_profiles.py
```

On Windows, run `py -3 install_profiles.py --dry-run` and then `py -3 install_profiles.py` from PowerShell or Command Prompt. The installer detects the standard macOS, Windows, Linux, and Flatpak locations. If it finds multiple initialized installations, specify the configuration root shown by **Help → Show Configuration Folder**.

```sh
python3 install_profiles.py --config-dir "/path/to/OrcaSlicer/config"
```

By default, files go into the existing `user/default/` local account. To target an existing named account folder, pass `--profile ACCOUNT_FOLDER`; use the folder name as it appears under `user/`. Cloud account folders are not inferred from account names, so choose the correct existing folder explicitly. The installer copies only `.json` and `.info` files under `profiles/`, keeping their machine, process, and filament hierarchy. It skips identical files. Changed files are backed up under `preset-backups/` in the configuration root before update. To restore a backed-up file, copy it to the same relative path under the chosen user profile while OrcaSlicer is closed. Run the installer again after pulling repository updates.

The machine preset includes no printer address or credentials. On updates, the installer retains connection fields already stored in the destination machine preset, including host, port, credentials, SSL, and authentication settings. Existing `.info` files stay in place so they keep their local or cloud identity. A fresh install uses the bundled `.info` files. After installation, reopen OrcaSlicer and select the presets above. The filament preset uses OrcaSlicer's bundled `Generic PLA @System` profile as its base. Select **Smooth High Temp Plate** to use the saved 65 °C bed setting if it matches your build surface.

If Python is unavailable, close OrcaSlicer and copy the contents of `profiles/` into the chosen `user/<account>/` folder while preserving the directory structure. Back up matching files first. Enter the printer host and credentials in OrcaSlicer on each new device if you send jobs over the network.
