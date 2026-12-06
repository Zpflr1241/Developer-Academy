use exercise::{join_with_count, longest_word, move_first_to_end};

fn strings(items: &[&str]) -> Vec<String> {
    let mut result = Vec::new();
    for item in items {
        result.push(item.to_string());
    }
    result
}

/// 빈 목록은 빈 문자열과 0을 돌려준다
#[test]
fn join_of_empty_list_is_empty_and_zero() {
    assert_eq!(join_with_count(Vec::new()), (String::new(), 0));
}

/// 이름이 하나면 쉼표 없이 그대로이고 개수는 1이다
#[test]
fn join_of_single_name_has_no_comma() {
    assert_eq!(join_with_count(strings(&["solo"])), ("solo".to_string(), 1));
}

/// 개수는 이어 붙인 문자열의 길이가 아니라 이름의 개수다
#[test]
fn count_is_number_of_names_not_text_length() {
    let (joined, count) = join_with_count(strings(&["가나다", "라마", "바"]));
    assert_eq!(joined, "가나다,라마,바");
    assert_eq!(count, 3);
}

/// 빈 벡터와 원소 하나짜리 벡터는 그대로 돌려준다
#[test]
fn move_first_handles_empty_and_single() {
    assert_eq!(move_first_to_end(Vec::new()), Vec::<String>::new());
    assert_eq!(move_first_to_end(strings(&["only"])), strings(&["only"]));
}

/// 나머지 단어의 상대적 순서가 바뀌지 않는다
#[test]
fn move_first_keeps_relative_order_of_rest() {
    assert_eq!(
        move_first_to_end(strings(&["1", "2", "3", "4", "5", "6"])),
        strings(&["2", "3", "4", "5", "6", "1"])
    );
}

/// 길이가 같으면 먼저 나온 단어를 고른다
#[test]
fn longest_word_prefers_first_on_tie() {
    assert_eq!(longest_word(strings(&["abc", "xyz", "q"])), "abc");
}

/// 빈 목록이면 빈 문자열을 돌려준다
#[test]
fn longest_word_of_empty_list_is_empty() {
    assert_eq!(longest_word(Vec::new()), "");
}

/// 길이는 문자 수가 아니라 바이트 수로 비교한다
#[test]
fn longest_word_compares_byte_length() {
    assert_eq!(longest_word(strings(&["abcde", "가나"])), "가나");
}
