# Reuse the machine's pinned nixpkgs; keep Python out of the user's global PATH.
{ pkgs ? import <nixpkgs> {} }:
let
  python = pkgs.python3.withPackages (p: with p; [
    numpy scipy trimesh manifold3d shapely pillow ezdxf mujoco
  ]);
in pkgs.buildEnv {
  name = "diy-lab";
  paths = [ python pkgs.poppler-utils pkgs.freecad pkgs.openscad-unstable ];
  pathsToLink = [ "/bin" ];
  postBuild = ''ln -s ${pkgs.freecad}/lib "$out/freecad-lib"'';
}
