{
  description = "Thyx SDDM theme";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  };

  outputs = { self, nixpkgs }:
    let
      systems = [
        "x86_64-linux"
        "aarch64-linux"
      ];

      forAllSystems = nixpkgs.lib.genAttrs systems;
    in
    {
      packages = forAllSystems (system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
        in
        {
          default = pkgs.callPackage ./default.nix { };
          thyx = self.packages.${system}.default;
        });

      checks = forAllSystems (system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
          package = self.packages.${system}.default;

          moduleEval = nixpkgs.lib.nixosSystem {
            inherit system;

            modules = [
              self.nixosModules.default

              {
                services.displayManager.sddm.thyx.enable = true;
                services.displayManager.sddm.wayland.enable = true;
              }
            ];
          };
        in
        {
          package = package;

          nixos-module = pkgs.runCommand "thyx-nixos-module-check" { } ''
            theme_dir="${package}/share/sddm/themes/thyx"
            config_file="$(sed -n 's/^ConfigFile=//p' "$theme_dir/metadata.desktop")"
            test "${moduleEval.config.services.displayManager.sddm.theme}" = "thyx"
            test -L "$theme_dir"
            test -f "$theme_dir/$config_file"
            test -f "$theme_dir/icons/shutdown.svg"
            test -e "${package}/share/sddm/themes/thyx/src/Main.qml"
            test -e "${package}/share/sddm/themes/thyx/backgrounds/cinder.mp4"
            test -e "${package}/share/sddm/themes/thyx/presets/cinder.conf"
            test -e "${package}/share/fonts/truetype/thyx/PlusJakartaSans-VariableFont_wght.ttf"
            test -e "${package}/share/fonts/truetype/thyx/PlusJakartaSans-Italic-VariableFont_wght.ttf"

            touch "$out"
          '';

          nixos-vm = pkgs.testers.runNixOSTest {
            name = "thyx-nixos-smoke";

            nodes.machine = { ... }: {
              imports = [
                self.nixosModules.default
              ];

              services.displayManager.sddm.thyx.enable = true;
              services.displayManager.sddm.wayland.enable = true;

              system.stateVersion = "25.11";
            };

            testScript = ''
              import shlex

              machine.wait_for_unit("multi-user.target")

              theme_dir = "/run/current-system/sw/share/sddm/themes/thyx"
              config_file = machine.succeed(f"sed -n 's/^ConfigFile=//p' {theme_dir}/metadata.desktop").strip()
              config_path = f"{theme_dir}/{config_file}"
              machine.succeed(f"test -f {shlex.quote(config_path)}")
              machine.succeed("test -f /run/current-system/sw/share/sddm/themes/thyx/src/Main.qml")
              machine.succeed("test -f /run/current-system/sw/share/sddm/themes/thyx/backgrounds/cinder.mp4")
              machine.succeed("test -f /run/current-system/sw/share/sddm/themes/thyx/presets/cinder.conf")

              machine.succeed("grep -q '^Current=thyx$' /etc/sddm.conf.d/00-nixos.conf")
              machine.succeed("grep -q '^ThemeDir=/run/current-system/sw/share/sddm/themes$' /etc/sddm.conf.d/00-nixos.conf")

              machine.succeed("command -v sddm")
              machine.succeed("command -v sddm-greeter-qt6 || command -v sddm-greeter")

              machine.wait_until_succeeds("systemctl is-active display-manager.service")
              config_log = f'Loading theme configuration from "{config_path}"'
              machine.wait_until_succeeds(f"journalctl -b --no-pager | grep -F {shlex.quote(config_log)}")
              machine.wait_until_succeeds("journalctl -b --no-pager | grep -F 'Loading file:///run/current-system/sw/share/sddm/themes/thyx/src/Main.qml'")
            '';
          };
        });

      nixosModules = {
        default = import ./module.nix;
        thyx = self.nixosModules.default;
      };
    };
}
