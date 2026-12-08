/// X03과 같은 결함 구현
pub fn pages_needed(items: i64, per_page: i64) -> i64 {
    items / per_page
}

fn main() {
    let expected = 4;
    // JUnit의 assertEquals(기대값, 실제값) 순서를 그대로 옮겨 썼다
    assert_eq!(expected, pages_needed(10, 3));
    println!("통과");
}
