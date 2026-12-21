#!/usr/bin/env bash
set -euo pipefail
target=x86_64-apple-darwin
rustup target add "$target"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cat > "$work/test.rs" <<'RS'
#[test]
fn darling_smoke() {
    assert_eq!(std::env::consts::OS, "macos");
    assert_eq!(std::thread::spawn(|| 42).join().unwrap(), 42);
}
RS

# Match the privileges and linker used by ClashRS's merge queue.
docker run --rm --init --cap-add SYS_ADMIN --cap-add SYS_PTRACE \
    --security-opt seccomp=unconfined --security-opt apparmor=unconfined \
    --user "$(id -u):$(id -g)" -v "$work:/work" -w /work \
    -v "$(rustc --print sysroot):/rust:ro" -v /tmp:/tmp \
    "$1" bash -euc '
        export PATH=/rust/bin:$PATH RUSTC_BOOTSTRAP=1
        rustc --test test.rs -o /work/smoke --target x86_64-apple-darwin \
            -Z unstable-options -C linker-flavor=darwin-lld -C linker=rust-lld \
            -C link-arg=-syslibroot -C link-arg=/opt/darling/libexec/darling
        /opt/darling-runner/run.sh /work/smoke
    ' | tee "$work/result"
grep -Fq 'test darling_smoke ... ok' "$work/result"
