{
  lib,
  stdenvNoCC,
  qt6,
}:

stdenvNoCC.mkDerivation {
  pname = "thyx";
  version = "1.0.0";

  src = ./.;

  dontBuild = true;
  dontConfigure = true;

  installPhase = ''
    runHook preInstall

    theme="$out/share/osyx/thyx"
    mkdir -p "$theme" "$out/share/sddm/themes" "$out/share/fonts/truetype"
    cp -r metadata.desktop LICENSE backgrounds icons presets src fonts "$theme/"
    ln -s "$theme" "$out/share/sddm/themes/thyx"
    ln -s "$theme/fonts" "$out/share/fonts/truetype/thyx"

    runHook postInstall
  '';

  passthru = {
    sddmThemeName = "thyx";
    qtQmlPackages = with qt6; [
      qtdeclarative
      qtmultimedia
      qt5compat
      qtsvg
    ];
  };

  meta = {
    description = "Thyx SDDM theme";
    homepage = "https://github.com/rccyx/thyx";
    license = lib.licenses.mit;
    platforms = lib.platforms.linux;
  };
}
