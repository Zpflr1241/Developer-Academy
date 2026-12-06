use exercise::{chunk_words, name_length_and_record, order_by_priority};

fn strings(items: &[&str]) -> Vec<String> {
    let mut result = Vec::new();
    for item in items {
        result.push(item.to_string());
    }
    result
}

/// 이름의 바이트 길이와 원래 레코드를 함께 돌려준다
#[test]
fn returns_name_length_and_whole_record() {
    let record = ("alice".to_string(), "dev".to_string(), 30);
    let (length, same) = name_length_and_record(record);
    assert_eq!(length, 5);
    assert_eq!(same, ("alice".to_string(), "dev".to_string(), 30));
}

/// primary가 비어 있지 않으면 순서를 유지한다
#[test]
fn keeps_order_when_primary_present() {
    assert_eq!(
        order_by_priority("main".to_string(), "backup".to_string()),
        ("main".to_string(), "backup".to_string())
    );
}

/// primary가 비어 있으면 두 값의 자리가 바뀐다
#[test]
fn swaps_when_primary_empty() {
    assert_eq!(
        order_by_priority(String::new(), "backup".to_string()),
        ("backup".to_string(), String::new())
    );
}

/// 한계를 넘기 전까지 단어를 이어 붙이고 남은 덩어리도 결과에 넣는다
#[test]
fn chunks_words_up_to_limit() {
    let chunks = chunk_words(strings(&["ab", "cd", "ef", "gh", "i"]), 4);
    assert_eq!(chunks, strings(&["abcd", "efgh", "i"]));
}
