use std::mem::size_of;

// 콜라츠 수열: 시작 값을 실행해 보기 전에는 길이를 알 수 없다
fn collatz(start: u64) -> Vec<u64> {
    let mut steps = Vec::new();
    let mut n = start;
    loop {
        steps.push(n);
        if n == 1 {
            break;
        }
        n = if n % 2 == 0 { n / 2 } else { 3 * n + 1 };
    }
    steps
}

fn main() {
    for start in [6, 7, 27] {
        let seq = collatz(start);
        println!("start = {:>2}, len = {:>3}, 마지막 값 = {}", start, seq.len(), seq[seq.len() - 1]);
    }

    // 용량을 미리 정하면 최소 그만큼은 재할당 없이 담을 수 있다 (문서가 약속하는 것은 "이상")
    let mut buf: Vec<u64> = Vec::with_capacity(2);
    println!("처음: len = {}, capacity = {}", buf.len(), buf.capacity());
    buf.push(10);
    buf.push(20);
    println!("두 개 추가: len = {}, capacity = {}", buf.len(), buf.capacity());
    buf.push(30); // 용량 초과: 더 큰 힙 버퍼로 옮겨 간다
    println!("세 개 추가: len = {}, capacity >= 3 ? {}", buf.len(), buf.capacity() >= 3);

    println!("Vec<u64> 변수 자체의 크기: {} 바이트", size_of::<Vec<u64>>());
}
