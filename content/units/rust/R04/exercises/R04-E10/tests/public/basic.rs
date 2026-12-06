use exercise::{flatten_groups, interleave, split_by_len};

fn strings(items: &[&str]) -> Vec<String> {
    let mut result = Vec::new();
    for item in items {
        result.push(item.to_string());
    }
    result
}

/// 길이 기준으로 짧은 단어와 긴 단어를 나누고 각자 입력 순서를 유지한다
#[test]
fn splits_short_and_long_words_in_order() {
    let (short, long) = split_by_len(strings(&["go", "rust", "c", "kotlin", "java"]), 4);
    assert_eq!(short, strings(&["go", "rust", "c", "java"]));
    assert_eq!(long, strings(&["kotlin"]));
}

/// 길이가 같은 두 벡터는 번갈아 합쳐진다
#[test]
fn interleaves_equal_length_vectors() {
    let merged = interleave(strings(&["a1", "a2", "a3"]), strings(&["b1", "b2", "b3"]));
    assert_eq!(merged, strings(&["a1", "b1", "a2", "b2", "a3", "b3"]));
}

/// 중첩된 벡터를 순서대로 하나로 이어 붙인다
#[test]
fn flattens_groups_in_order() {
    let groups = vec![strings(&["x", "y"]), strings(&["z"]), strings(&["w"])];
    assert_eq!(flatten_groups(groups), strings(&["x", "y", "z", "w"]));
}
