# Developer Academy 채점 샌드박스: Rust 1.96 (표준 라이브러리만, 오프라인 빌드)
# 빌드: docker build -f images/rust/Dockerfile -t devacademy-runner-rust:1.96 platform/runner
FROM rust:1.96.0-slim-bookworm@sha256:4732ca96fd086cb9be682050c3f0176288eebaac2b80aa2bcefccfaf198e1950
COPY images/limited-run /opt/runner/bin/limited-run
RUN chmod 0755 /opt/runner/bin/limited-run \
 && groupadd -g 10001 runner \
 && useradd -u 10001 -g 10001 -M -d /work -s /usr/sbin/nologin runner
# rustup 프록시를 거치지 않고 툴체인 바이너리를 직접 호출한다 (읽기 전용 루트 파일 시스템에서 동작)
ENV PATH=/usr/local/rustup/toolchains/1.96.0-x86_64-unknown-linux-gnu/bin:$PATH \
    LANG=C.UTF-8 LC_ALL=C.UTF-8 HOME=/tmp \
    CARGO_HOME=/tmp/cargo-home CARGO_NET_OFFLINE=true CARGO_TERM_COLOR=never \
    CARGO_INCREMENTAL=0
USER 10001:10001
WORKDIR /work
CMD ["sleep", "300"]
