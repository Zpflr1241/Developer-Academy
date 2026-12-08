fn main() {
    let mut line = String::new();
    // 결과를 처리하지 않고 버렸다: 경고가 나지만 컴파일은 된다
    std::io::stdin().read_line(&mut line);

    // 선언만 하고 읽지 않는 변수: 역시 경고
    let limit = 100;

    let n = line.trim().parse::<i64>().expect("정수가 아니다");
    println!("n + 1 = {}", n + 1);
}
