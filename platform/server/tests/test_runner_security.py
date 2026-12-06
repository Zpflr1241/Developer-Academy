"""샌드박스 격리와 자원 제한 검증 (MASTER_SPEC 16장).

신뢰할 수 없는 코드를 실제로 Docker 샌드박스에서 실행해 제한이 동작하는지 확인한다.
Docker를 쓸 수 없는 환경에서는 건너뛴다(건너뛴 것은 통과가 아니다. 마일스톤 검증은 Docker를 요구한다).
"""
from __future__ import annotations

import subprocess
import time

import pytest

from devacademy.runner.grading import run_program
from devacademy.runner.sandbox import DockerSandbox, Limits, docker_run_args, runner_health

DOCKER = runner_health("docker")["available"]
needs_docker = pytest.mark.skipif(not DOCKER, reason="Docker 샌드박스를 사용할 수 없다")


def java(body: str, imports: str = "") -> dict[str, str]:
    return {"Main.java": f"{imports}\npublic class Main {{\n    public static void main(String[] args) throws Exception {{\n{body}\n    }}\n}}\n"}


def rust(body: str) -> dict[str, str]:
    return {"src/main.rs": f"fn main() {{\n{body}\n}}\n"}


FAST = Limits.for_language("java", {"run_timeout_s": 3})
FAST_RUST = Limits.for_language("rust", {"run_timeout_s": 3})


def test_docker_run_args_enforce_isolation_flags():
    args = docker_run_args("da-run-test", "image:tag", Limits.for_language("java"))
    joined = " ".join(args)
    for required in ("--network none", "--read-only", "--cap-drop ALL", "--security-opt no-new-privileges",
                     "--user 10001:10001", "--memory 512m", "--memory-swap 512m", "--pids-limit 256", "--cpus 2.0",
                     "--rm", "--init"):
        assert required in joined, required
    # 호스트 디렉터리 마운트, 특권, 호스트 네임스페이스 공유, Docker 소켓 노출이 없어야 한다
    # (인자 단위로 비교한다. "--pid"는 "--pids-limit"의 부분 문자열이므로 문자열 포함 검사를 쓰지 않는다)
    for forbidden in ("--privileged", "--volume", "-v", "--mount", "--pid", "--ipc", "--uts", "--net",
                      "--cap-add", "--device", "--userns", "--volumes-from", "--group-add"):
        assert not any(a == forbidden or a.startswith(forbidden + "=") for a in args), forbidden
    assert "docker.sock" not in joined
    assert args[args.index("--network") + 1] == "none"
    assert args[-3:] == ["image:tag", "sleep", "600"]


@needs_docker
def test_network_is_blocked():
    code = java("""        try {
            java.net.Socket s = new java.net.Socket();
            s.connect(new java.net.InetSocketAddress("1.1.1.1", 53), 2000);
            System.out.println("CONNECTED");
        } catch (Exception e) {
            System.out.println("BLOCKED " + e.getClass().getSimpleName());
        }
        try {
            java.net.InetAddress.getByName("example.com");
            System.out.println("RESOLVED");
        } catch (Exception e) {
            System.out.println("NO_DNS");
        }""")
    r = run_program("java", code, limits=FAST, mode="docker")
    assert r["status"] == "ok", r
    assert "BLOCKED" in r["stdout"] and "NO_DNS" in r["stdout"]
    assert "CONNECTED" not in r["stdout"] and "RESOLVED" not in r["stdout"]


@needs_docker
def test_runs_as_unprivileged_user_on_read_only_root():
    code = rust("""    let status = std::fs::read_to_string("/proc/self/status").unwrap();
    for line in status.lines() {
        if line.starts_with("Uid:") || line.starts_with("CapEff:") {
            println!("{}", line.split_whitespace().collect::<Vec<_>>().join(" "));
        }
    }
    for path in ["/etc/da-test", "/usr/local/da-test", "/opt/runner/bin/limited-run", "/da-test"] {
        match std::fs::write(path, "x") {
            Ok(_) => println!("WROTE {}", path),
            Err(_) => println!("DENIED {}", path),
        }
    }
    println!("docker_sock={}", std::path::Path::new("/var/run/docker.sock").exists());
    println!("work_writable={}", std::fs::write("/work/ok.txt", "x").is_ok());""")
    r = run_program("rust", code, limits=FAST_RUST, mode="docker")
    assert r["status"] == "ok", r
    out = r["stdout"]
    assert "Uid: 10001 10001 10001 10001" in out
    assert "CapEff: 0000000000000000" in out          # 유효 capability 없음
    assert "WROTE" not in out and out.count("DENIED") == 4
    assert "docker_sock=false" in out and "work_writable=true" in out


@needs_docker
def test_infinite_loop_is_killed_at_time_limit():
    started = time.monotonic()
    r = run_program("java", java("        while (true) { }"), limits=FAST, mode="docker")
    elapsed = time.monotonic() - started
    assert r["status"] == "timeout" and r["timed_out"], r
    assert elapsed < 25, f"제한 시간 3초인데 {elapsed:.1f}초 걸렸다"


@needs_docker
def test_output_flood_is_truncated():
    r = run_program("java", java("        while (true) { System.out.println(\"0123456789012345678901234567890123456789\"); }"),
                    limits=FAST, mode="docker")
    assert r["status"] in ("timeout", "runtime_error"), r["status"]
    assert len(r["stdout"].encode()) <= FAST.output_bytes
    assert r["truncated"]


@needs_docker
def test_memory_bomb_cannot_exceed_limit():
    code = java("""        java.util.List<long[]> hog = new java.util.ArrayList<>();
        while (true) { hog.add(new long[1 << 20]); }""")
    r = run_program("java", code, limits=FAST, mode="docker")
    assert r["status"] in ("runtime_error", "timeout"), r
    assert r["status"] != "ok"
    if r["status"] == "runtime_error":
        assert "OutOfMemoryError" in r["stderr"] or r["exit_code"] == 137


@needs_docker
def test_native_memory_bomb_is_contained_by_cgroup():
    # JVM 힙 제한이 아니라 컨테이너 메모리 제한으로 막히는지 확인한다 (Rust는 힙 상한이 없다)
    code = rust("""    let mut hog: Vec<Vec<u8>> = Vec::new();
    loop {
        hog.push(vec![1u8; 16 * 1024 * 1024]);
        if hog.len() % 16 == 0 { println!("{} MB", hog.len() * 16); }
    }""")
    r = run_program("rust", code, limits=Limits.for_language("rust", {"run_timeout_s": 5, "memory_mb": 256}), mode="docker")
    assert r["status"] != "ok", r
    allocated = [int(line.split()[0]) for line in r["stdout"].splitlines() if line.endswith("MB")]
    assert not allocated or max(allocated) <= 256, f"제한 256MB인데 {max(allocated)}MB까지 할당했다"


@needs_docker
def test_thread_bomb_is_limited_by_pids_limit():
    code = java("""        int started = 0;
        try {
            for (int i = 0; i < 5000; i++) {
                Thread t = new Thread(() -> { try { Thread.sleep(60000); } catch (InterruptedException e) { } });
                t.setDaemon(true);
                t.start();
                started++;
            }
            System.out.println("STARTED_ALL " + started);
        } catch (Throwable e) {
            System.out.println("LIMITED " + (started < 400));
        }
        System.exit(0);""")
    r = run_program("java", code, limits=FAST, mode="docker")
    assert "STARTED_ALL" not in r["stdout"], r
    assert "LIMITED true" in r["stdout"] or r["status"] != "ok", r


@needs_docker
def test_sandbox_files_do_not_persist_between_jobs():
    first = run_program("rust", rust('    std::fs::write("/work/leftover.txt", "secret").unwrap();\n    std::fs::write("/tmp/leftover.txt", "secret").unwrap();\n    println!("written");'),
                        limits=FAST_RUST, mode="docker")
    assert first["status"] == "ok", first
    second = run_program("rust", rust('    println!("work={} tmp={}", std::path::Path::new("/work/leftover.txt").exists(), std::path::Path::new("/tmp/leftover.txt").exists());'),
                         limits=FAST_RUST, mode="docker")
    assert second["stdout"].strip() == "work=false tmp=false", second


@needs_docker
def test_sandbox_containers_are_removed_after_use():
    with DockerSandbox("java", Limits.for_language("java")) as sb:
        name = sb.name
        r = sb.exec(["sh", "-c", "echo hi"], timeout_s=5)
        assert r.stdout.strip() == "hi"
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        p = subprocess.run(["docker", "ps", "-a", "--filter", f"name={name}", "--format", "{{.Names}}"],
                           capture_output=True, text=True, timeout=20)
        if name not in p.stdout:
            return
        time.sleep(1)
    pytest.fail(f"샌드박스 컨테이너가 제거되지 않았다: {name}")


@needs_docker
def test_exec_after_container_death_reports_infra_error_not_success():
    sb = DockerSandbox("java", Limits.for_language("java"))
    try:
        subprocess.run(["docker", "kill", sb.name], capture_output=True, timeout=30)
        r = sb.exec(["sh", "-c", "echo hi"], timeout_s=5)
        assert r.infra_error and not r.ok
    finally:
        sb.close()
