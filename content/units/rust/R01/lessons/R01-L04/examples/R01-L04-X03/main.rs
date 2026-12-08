fn main() {
    // 관용구 (a): 한 줄을 읽어 정수 하나로 바꾼다
    let mut line = String::new();
    std::io::stdin().read_line(&mut line).expect("입력을 읽지 못했다");
    let n = line.trim().parse::<i64>().expect("정수가 아니다");

    // 읽은 줄에는 줄바꿈 문자까지 들어 있다. {:?}로 보면 드러난다
    println!("읽은 줄  : {:?}", line);
    println!("trim 결과: {:?}", line.trim());
    println!("n = {n}, n * 3 = {}", n * 3);
}
