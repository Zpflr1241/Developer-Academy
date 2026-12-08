// if는 R03에서 정식으로 배운다. Java의 if와 같은 뜻이며 조건에 괄호를 쓰지 않고 중괄호는 생략할 수 없다.
fn clamp_percent(v: i32) -> i32 {
    if v < 0 {
        return 0;
    }
    if v > 100 {
        return 100;
    }
    v
}

fn min_max(a: i32, b: i32) -> (i32, i32) {
    if a <= b {
        return (a, b);
    }
    (b, a)
}

fn divmod(n: u32, d: u32) -> (u32, u32) {
    (n / d, n % d)
}

fn main() {
    println!("{} {} {}", clamp_percent(-20), clamp_percent(55), clamp_percent(130));

    let (lo, hi) = min_max(9, 4);
    println!("lo = {}, hi = {}", lo, hi);

    let pair = divmod(17, 5);
    println!("튜플 그대로: {:?}", pair);
    let (q, r) = divmod(17, 5);
    println!("몫 = {}, 나머지 = {}", q, r);
    println!("첫 번째 값만: {}", divmod(100, 7).0);
}
