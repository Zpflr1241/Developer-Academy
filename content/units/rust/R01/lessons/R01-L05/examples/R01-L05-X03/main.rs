/// 결함이 있는 구현: 나머지가 있을 때 한 쪽을 더하지 않는다
pub fn pages_needed(items: i64, per_page: i64) -> i64 {
    items / per_page
}

fn main() {
    assert_eq!(pages_needed(9, 3), 3);
    println!("9개를 3개씩: 통과");

    // 왼쪽에 실제값(함수 호출), 오른쪽에 기대값을 둔다
    assert_eq!(pages_needed(10, 3), 4, "10개를 3개씩 담으면 4쪽");
    println!("10개를 3개씩: 통과");
}
