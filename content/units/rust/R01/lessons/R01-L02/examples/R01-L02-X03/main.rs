// rand는 crates.io에 있는 난수 라이브러리 크레이트의 이름이다.
// 다른 크레이트를 쓰려면 먼저 Cargo.toml의 [dependencies]에 적어야 한다.
// 이 플랫폼의 Cargo.toml에는 의존성이 하나도 없으므로 rustc는 rand를 찾지 못한다.
// use 선언의 정식 설명은 R12에서 한다. 여기서는 주어진 형태를 그대로 읽는다.
use rand::Rng;

fn main() {
    println!("이 줄은 실행되지 않는다");
}
