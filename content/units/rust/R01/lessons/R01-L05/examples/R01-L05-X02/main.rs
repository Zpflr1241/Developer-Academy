/// 물건 items개를 한 쪽에 per_page개씩 담을 때 필요한 쪽 수 (나머지가 있으면 한 쪽 더)
pub fn pages_needed(items: i64, per_page: i64) -> i64 {
    (items + per_page - 1) / per_page
}

/// 흔한 실수: 정수 나눗셈만 하면 나머지가 버려져 한 쪽이 모자란다
pub fn pages_naive(items: i64, per_page: i64) -> i64 {
    items / per_page
}

/// 한 사례의 기대값과 두 구현의 실제값을 한 줄로 출력한다
fn show(items: i64, per_page: i64, expected: i64) {
    let a = pages_needed(items, per_page);
    let b = pages_naive(items, per_page);
    println!(
        "{:>5} {:>8} | {:>8} | {:>6} {:>5} | {:>5} {:>5}",
        items, per_page, expected, a, a == expected, b, b == expected
    );
}

fn main() {
    println!(
        "{:>5} {:>8} | {:>8} | {:>6} {:>5} | {:>5} {:>5}",
        "items", "per_page", "expected", "needed", "same", "naive", "same"
    );
    show(9, 3, 3);
    show(10, 3, 4);
    show(1, 5, 1);
    show(0, 5, 0);
}
