use exercise::{flatten_groups, interleave, split_by_len};

fn strings(items: &[&str]) -> Vec<String> {
    let mut result = Vec::new();
    for item in items {
        result.push(item.to_string());
    }
    result
}

/// 각 문자열이 가진 힙 버퍼의 주소를 모은다 (비어 있지 않은 문자열만 사용한다)
fn buffer_addresses(items: &[String]) -> Vec<usize> {
    let mut result = Vec::new();
    for item in items {
        result.push(item.as_ptr() as usize);
    }
    result
}

fn assert_moved_not_copied(output: &[String], input_addresses: &[usize]) {
    for address in buffer_addresses(output) {
        assert!(
            input_addresses.contains(&address),
            "결과 문자열이 입력과 다른 힙 버퍼를 쓴다: 복제한 것으로 보인다"
        );
    }
}

/// 길이가 limit과 같은 단어는 짧은 쪽에 들어간다
#[test]
fn word_with_exactly_limit_length_is_short() {
    let (short, long) = split_by_len(strings(&["abc", "abcd", "ab"]), 3);
    assert_eq!(short, strings(&["abc", "ab"]));
    assert_eq!(long, strings(&["abcd"]));
}

/// 길이는 문자 수가 아니라 바이트 수로 잰다
#[test]
fn split_uses_byte_length() {
    let (short, long) = split_by_len(strings(&["가나", "ab", "가"]), 3);
    assert_eq!(short, strings(&["ab", "가"]));
    assert_eq!(long, strings(&["가나"]));
}

/// 빈 벡터와 limit 0, 큰 limit을 처리한다
#[test]
fn split_handles_empty_and_extreme_limits() {
    assert_eq!(split_by_len(Vec::new(), 5), (Vec::new(), Vec::new()));
    let (short, long) = split_by_len(strings(&["a", "bb"]), 0);
    assert!(short.is_empty());
    assert_eq!(long, strings(&["a", "bb"]));
    let (short, long) = split_by_len(strings(&["a", "bb"]), 100);
    assert_eq!(short, strings(&["a", "bb"]));
    assert!(long.is_empty());
}

/// 앞 벡터가 더 길면 남은 원소를 순서대로 뒤에 붙인다
#[test]
fn interleave_appends_rest_of_longer_first_vector() {
    let merged = interleave(strings(&["a1", "a2", "a3", "a4"]), strings(&["b1"]));
    assert_eq!(merged, strings(&["a1", "b1", "a2", "a3", "a4"]));
}

/// 뒤 벡터가 더 길면 남은 원소를 순서대로 뒤에 붙인다
#[test]
fn interleave_appends_rest_of_longer_second_vector() {
    let merged = interleave(strings(&["a1", "a2"]), strings(&["b1", "b2", "b3", "b4"]));
    assert_eq!(merged, strings(&["a1", "b1", "a2", "b2", "b3", "b4"]));
}

/// 한쪽이 비어 있으면 다른 쪽이 그대로 나오고 둘 다 비면 빈 벡터다
#[test]
fn interleave_with_empty_side() {
    assert_eq!(interleave(Vec::new(), strings(&["x", "y"])), strings(&["x", "y"]));
    assert_eq!(interleave(strings(&["x", "y"]), Vec::new()), strings(&["x", "y"]));
    assert_eq!(interleave(Vec::new(), Vec::new()), Vec::<String>::new());
}

/// 빈 그룹이 섞여 있어도 나머지 순서가 유지된다
#[test]
fn flatten_skips_empty_groups_and_keeps_order() {
    let groups = vec![Vec::new(), strings(&["p", "q"]), Vec::new(), strings(&["r"])];
    assert_eq!(flatten_groups(groups), strings(&["p", "q", "r"]));
    assert_eq!(flatten_groups(Vec::new()), Vec::<String>::new());
}

/// 그룹 안의 순서도 뒤집히지 않는다
#[test]
fn flatten_keeps_order_inside_groups() {
    let groups = vec![strings(&["1", "2", "3"]), strings(&["4", "5"])];
    assert_eq!(flatten_groups(groups), strings(&["1", "2", "3", "4", "5"]));
}

/// split_by_len은 문자열을 복제하지 않고 같은 힙 버퍼를 옮긴다
#[test]
fn split_moves_buffers_without_copying() {
    let words = strings(&["alpha", "be", "gamma", "d"]);
    let before = buffer_addresses(&words);
    let (short, long) = split_by_len(words, 2);
    assert_moved_not_copied(&short, &before);
    assert_moved_not_copied(&long, &before);
}

/// interleave는 문자열을 복제하지 않고 같은 힙 버퍼를 옮긴다
#[test]
fn interleave_moves_buffers_without_copying() {
    let a = strings(&["one", "two", "three"]);
    let b = strings(&["four", "five"]);
    let mut before = buffer_addresses(&a);
    before.extend(buffer_addresses(&b));
    let merged = interleave(a, b);
    assert_eq!(merged.len(), 5);
    assert_moved_not_copied(&merged, &before);
}

/// flatten_groups는 문자열을 복제하지 않고 같은 힙 버퍼를 옮긴다
#[test]
fn flatten_moves_buffers_without_copying() {
    let groups = vec![strings(&["red", "green"]), strings(&["blue"])];
    let mut before = Vec::new();
    for group in &groups {
        before.extend(buffer_addresses(group));
    }
    let flat = flatten_groups(groups);
    assert_eq!(flat.len(), 3);
    assert_moved_not_copied(&flat, &before);
}
