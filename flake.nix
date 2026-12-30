# Development shell with mdBook, the link checker, the tool that makes the reference, and Python for the questions of the guide.
{
  description = "How the macOS desktop works, as a book";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    # Puts the definitions into the pages, and checks them. Its nixpkgs is its own, so that it is built as it was tested.
    skylight-idl.url = "github:SugarplumProject/skylight-idl";
  };

  outputs =
    { nixpkgs, skylight-idl, ... }:
    let
      systems = [
        "aarch64-darwin"
        "x86_64-linux"
        "aarch64-linux"
      ];
      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
    in
    {
      devShells = forAllSystems (pkgs: {
        default = pkgs.mkShellNoCC {
          packages = with pkgs; [
            git
            just
            lychee
            mdbook
            mdbook-mermaid
            python3
            skylight-idl.packages.${stdenv.hostPlatform.system}.default
          ];
        };
      });

      formatter = forAllSystems (pkgs: pkgs.nixfmt);
    };
}
