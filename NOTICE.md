# Notice – trademarks and third-party material

- **EMCO** and **PC Turn** are trademarks of EMCO GmbH (formerly EMCO Maier Ges.m.b.H., Hallein, Austria).
  This project is not affiliated with or endorsed by EMCO. The machine schematic in this repository is an independent
  redrawing of the lathe's electrical documentation, updated for the retrofit and made to keep an old machine
  serviceable. The scans of the original documentation are **not** included.
- **Mesa**, **7I76EU** and related product names belong to Mesa Electronics. Pin and jumper data were taken from
  the publicly available *7I76EU manual V1.14*; the manual itself is **not** included.
- **SIEMENS** and **SINUMERIK** are trademarks of Siemens AG; **Rafi** is a trademark of RAFI GmbH & Co. KG.
  The EMCO machine keyboards (X9B000 USB, X9A000 serial) follow the Sinumerik 840D/810D layout. Their protocols in
  `tools/emco_panel.md` were worked out for interoperability with LinuxCNC: the USB protocol by observing the
  device, the serial protocol by analysing a licensed copy of EMCO's PC software (WinNC's keyboard and machine-interface
  drivers and EMCO's keyboard diagnostic tool). Only the resulting protocol description is published; no EMCO, Siemens or Rafi
  software, firmware or data files are included. The panel drawings in `linuxcnc/emco_pc_turn50_7i76eu/branding/`
  are redrawings and do not show the Siemens logo.
- **LinuxCNC**, **QElectroTech** and **SolidCraft** are the names of their respective projects/products.
- The standard symbols embedded in the `.qet` files come from the QElectroTech element collection and remain
  under the QElectroTech elements license.

The GPLv3 license in [LICENSE](LICENSE) applies to the original work in this repository (generator scripts,
custom symbols, the retrofit drawings and design, the LinuxCNC configuration, the CAD parts) and does not grant any rights to
third-party material.
