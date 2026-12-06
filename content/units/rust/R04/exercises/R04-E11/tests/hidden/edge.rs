use exercise::{chunk_words, name_length_and_record, order_by_priority};

fn strings(items: &[&str]) -> Vec<String> {
    let mut result = Vec::new();
    for item in items {
        result.push(item.to_string());
    }
    result
}

/// 이름 길이는 문자 수가 아니라 바이트 수다
#[test]
fn name_length_counts_bytes() {
    let record = ("홍길동".to_string(), "개발".to_string(), 41);
    let (length, same) = name_length_and_record(record);
    assert_eq!(length, 9);
    assert_eq!(same.0, "홍길동");
    assert_eq!(same.1, "개발");
    assert_eq!(same.2, 41);
}

/// 이름이 비어 있으면 길이는 0이고 레코드는 그대로다
#[test]
fn empty_name_gives_zero_length() {
    let (length, same) = name_length_and_record((String::new(), "ops".to_string(), 0));
    assert_eq!(length, 0);
    assert_eq!(same, (String::new(), "ops".to_string(), 0));
}

/// fallback만 비어 있고 primary가 있으면 순서를 유지한다
#[test]
fn empty_fallback_keeps_order() {
    assert_eq!(
        order_by_priority("main".to_string(), String::new()),
        ("main".to_string(), String::new())
    );
}

/// 둘 다 비어 있으면 둘 다 빈 문자열이다
#[test]
fn both_empty_gives_two_empty_strings() {
    assert_eq!(order_by_priority(String::new(), String::new()), (String::new(), String::new()));
}

/// 두 값이 모두 있어도 primary가 비어 있지 않은 한 자리가 바뀌지 않는다
#[test]
fn does_not_swap_two_non_empty_values() {
    assert_eq!(
        order_by_priority("b".to_string(), "a".to_string()),
        ("b".to_string(), "a".to_string())
    );
}

/// 합친 길이가 limit과 정확히 같으면 같은 덩어리에 들어간다
#[test]
fn exact_fit_stays_in_same_chunk() {
    assert_eq!(chunk_words(strings(&["ab", "cd"]), 4), strings(&["abcd"]));
}

/// limit보다 긴 단어는 혼자 하나의 덩어리가 된다
#[test]
fn oversized_word_forms_its_own_chunk() {
    assert_eq!(
        chunk_words(strings(&["abcdef", "x", "yz"]), 3),
        strings(&["abcdef", "xyz"])
    );
}

/// 단어가 없으면 덩어리도 없다
#[test]
fn no_words_gives_no_chunks() {
    assert_eq!(chunk_words(Vec::new(), 10), Vec::<String>::new());
}

/// 길이는 바이트로 잰다
#[test]
fn chunk_length_is_measured_in_bytes() {
    assert_eq!(
        chunk_words(strings(&["가나", "다", "라"]), 9),
        strings(&["가나다", "라"])
    );
}

/// 단어 하나만 있으면 그 단어가 하나의 덩어리다
#[test]
fn single_word_gives_single_chunk() {
    assert_eq!(chunk_words(strings(&["solo"]), 100), strings(&["solo"]));
}
