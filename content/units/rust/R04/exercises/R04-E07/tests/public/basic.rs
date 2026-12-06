use exercise::{join_with_count, longest_word, move_first_to_end};

fn strings(items: &[&str]) -> Vec<String> {
    let mut result = Vec::new();
    for item in items {
        result.push(item.to_string());
    }
    result
}

/// 이름을 쉼표로 이어 붙이고 개수를 함께 돌려준다
#[test]
fn joins_names_and_counts_them() {
    let (joined, count) = join_with_count(strings(&["kim", "lee", "park"]));
    assert_eq!(joined, "kim,lee,park");
    assert_eq!(count, 3);
}

/// 첫 단어가 맨 뒤로 가고 나머지 순서는 유지된다
#[test]
fn moves_first_word_to_end() {
    assert_eq!(
        move_first_to_end(strings(&["a", "b", "c", "d"])),
        strings(&["b", "c", "d", "a"])
    );
}

/// 가장 긴 단어를 찾는다
#[test]
fn finds_longest_word() {
    assert_eq!(longest_word(strings(&["go", "rust", "java"])), "rust");
}
