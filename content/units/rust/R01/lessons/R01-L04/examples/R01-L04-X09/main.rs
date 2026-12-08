fn main() {
    let mut line = String::new();
    std::io::stdin().read_line(&mut line).expect("입력을 읽지 못했다");
    println!("받은 입력: {:?}", line);
    let n = line.trim().parse::<i64>().expect("정수가 아니다");
    println!("n = {n}");
}
