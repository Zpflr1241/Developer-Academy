use std::io;

fn main() {
    // 표준 입력 한 줄을 u8로 읽는 부분은 R01-L04에서 본 형태를 그대로 쓴다.
    let mut line = String::new();
    io::stdin().read_line(&mut line).unwrap();
    let level: u8 = line.trim().parse().unwrap();

    println!("현재 값: {}", level);
    let next = level + 1;
    println!("다음 값: {}", next);
}
