fn main() {
    // 실행할 때마다 달라질 수 있는 값 (명령행 인자 개수에 따라 결정)
    let n = std::env::args().count() + 4;

    // 배열 [T; N]의 길이 N은 컴파일 시점 상수여야 한다
    let buffer = [0u8; n];
    println!("{}", buffer.len());
}
