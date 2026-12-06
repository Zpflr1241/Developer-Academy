fn archive(line: String) -> usize {
    line.len()
}

fn main() {
    let line = String::from("event");
    let urgent = line.len() > 3;

    if urgent {
        let size = archive(line); // 조건이 참일 때만 이동한다
        println!("보관한 크기: {}", size);
    }

    // 컴파일러는 urgent의 실제 값과 관계없이 "이동했을 수도 있다"고 판단한다
    println!("원본: {}", line);
}
