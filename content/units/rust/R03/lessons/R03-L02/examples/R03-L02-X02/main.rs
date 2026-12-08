// 두 값을 튜플로 묶어 한꺼번에 분기한다.
fn describe(n: u32) {
    match (n % 3, n % 5) {
        (0, 0) => println!("{:>2}: 3과 5의 배수", n),
        (0, _) => println!("{:>2}: 3의 배수", n),
        (_, 0) => println!("{:>2}: 5의 배수", n),
        _ => println!("{:>2}: 해당 없음", n),
    }
}

fn main() {
    for n in [1, 3, 5, 10, 15] {
        describe(n);
    }

    // bool 두 개의 조합은 네 가지이고 네 가지를 모두 적으면 철저하다.
    let (raining, has_umbrella) = (true, false);
    let advice = match (raining, has_umbrella) {
        (true, true) => 1,
        (true, false) => 2,
        (false, true) => 3,
        (false, false) => 4,
    };
    println!("advice = {}", advice);
}
