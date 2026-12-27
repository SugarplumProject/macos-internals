# List available recipes
default:
    @just --list

# Build the book into book/
build:
    mdbook-mermaid install .
    mdbook build

# Build the book, open it in a browser and rebuild it on every change
serve:
    mdbook-mermaid install .
    mdbook serve --open

# Read our Rust declarations again, from a commit of the Rust repository
rust-view repository commit="HEAD":
    python3 -B preprocessor/rust_view.py {{ quote(repository) }} --commit {{ quote(commit) }}

# Test the page generator, and check the links in the files and in the built book; `just check --web` also checks web links
check mode="": test build
    #!/usr/bin/env bash
    set -euo pipefail
    offline=(--offline)
    case "{{ mode }}" in
        '') ;;
        --web) offline=() ;;
        *) echo 'Usage: just check [--web]' >&2; exit 2 ;;
    esac
    files=()
    while IFS= read -r -d '' file; do
        if [[ -f $file ]]; then files+=("$file"); fi
    done < <(git ls-files -coz --exclude-standard -- '*.md')
    if ((${#files[@]} == 0)); then echo 'check: git listed no Markdown files' >&2; exit 1; fi
    lychee "${offline[@]}" --include-fragments --no-progress -- "${files[@]}"
    # mdBook makes its own heading anchors, so check the pages it wrote too. The 404 page has links from the site's root.
    lychee --offline --include-fragments --no-progress --exclude-path 'book/(404|print|toc)\.html' -- 'book/**/*.html'

# Test the page generator
test:
    python3 -B -m unittest discover -s preprocessor
