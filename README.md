# CR-10S OrcaSlicer presets

Standard profiles for a 2018 Creality CR-10S with a 0.4 mm nozzle, a Bowden extruder, and Hatchbox PLA.

| Preset | Select |
| --- | --- |
| Printer | Creality CR-10S 0.4 nozzle |
| Process | CR-10S 0.20 mm Standard |
| Filament | CR-10S Hatchbox PLA Standard |

The filament preset uses 210 °C for the first layer and 205 °C afterward. The process uses Arachne walls, slower overhangs, and a 25 mm/s external bridge speed. It defaults to supports off. Enable support where a model needs it.

## Install on another device

1. Clone this repository on that device. Use OrcaSlicer 2.5.3, the version used to validate these profiles, or a compatible version. Open **Help → Show Configuration Folder**.
2. Quit OrcaSlicer. Merge the contents of `profiles/` into `user/default/` in that folder for a local profile. If you use OrcaCloud, use your active account's folder under `user/` instead. Keep the `machine`, `process`, and `filament` directory structure. Back up any existing matching files before replacing them.
3. Reopen OrcaSlicer and select the presets listed above. The filament preset uses OrcaSlicer's bundled `Generic PLA @System` profile as its base. Select **Smooth High Temp Plate** to use the saved 65 °C bed setting if it matches your build surface.
4. If you send jobs directly to the printer, enter its host address and any credentials on that device. The repository copy of the printer preset leaves those fields blank.

To pull updates, run `git pull` in this clone and repeat the file-copy step while OrcaSlicer is closed.
