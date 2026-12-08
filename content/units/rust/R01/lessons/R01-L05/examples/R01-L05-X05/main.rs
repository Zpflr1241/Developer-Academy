pub fn pages_needed(items: i64, per_page: i64) -> i64 {
    // 마지막 식 뒤에 세미콜론을 붙였다
    (items + per_page - 1) / per_page;
}

fn main() {
    println!("{}", pages_needed(10, 3));
}
